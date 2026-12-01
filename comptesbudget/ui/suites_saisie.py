"""Ce que demande la fenêtre de saisie en plus de l'opération elle-même :
une règle de catégorisation (« 🧠 Mémoriser ») et une opération récurrente.

Commun aux trois écrans qui ouvrent cette fenêtre : Opérations, Catégories
et la Recherche globale. Avant, seul Opérations traitait ces deux cases ;
depuis les deux autres, elles étaient ignorées sans un mot (audit
indépendant du 04-11-2026, U01).

Appelé une fois l'opération enregistrée.
"""

import sqlite3
import uuid
from datetime import date

from PySide6.QtWidgets import QMessageBox

from ..accords import accorde, pluriel
from ..constants import FREQUENCIES
from ..erreurs import erreur_en_clair
from ..rules import apply_rules_to_tx
from .widgets import confirmer


def appliquer_suites(parent, db, v: dict, v_db: dict) -> int:
    """Crée la règle et la récurrence demandées dans la fenêtre.

    `v` : les valeurs de la fenêtre (avec les demandes « _create_… ») ;
    `v_db` : l'opération telle qu'enregistrée. Si l'une des deux créations
    échoue, on le dit : l'opération est enregistrée, mais ce n'est pas un
    succès complet (audit T05). Rend le nombre d'opérations de l'historique
    recatégorisées par la nouvelle règle."""
    recategorisees = 0
    suites = (
        ("Règle non créée", "la règle de catégorisation",
         lambda: creer_regle(parent, db, {
             "_create_rule": v.get("_create_rule"),
             "_rule": v.get("_rule"),
             "categorie": v_db.get("categorie"),
             "sous_cat": v_db.get("sous_cat"),
             "montant": v_db.get("montant")})),
        ("Récurrence non créée", "l'opération récurrente",
         lambda: creer_recurrence(parent, db, {
             "_create_recurring": v.get("_create_recurring"),
             "_recurring": v.get("_recurring")}, v_db)),
    )
    for titre, quoi, creer in suites:
        try:
            recategorisees += creer() or 0
        except (sqlite3.Error, OSError) as e:
            QMessageBox.warning(
                parent, titre,
                f"L'opération est bien enregistrée, mais {quoi} n'a pas "
                f"pu être créée.\n\n{erreur_en_clair(e)}\n\nVous pouvez "
                "la créer de nouveau en modifiant l'opération.")
    return recategorisees


def creer_recurrence(parent, db, v: dict, tx_data: dict) -> int:
    """Crée une opération récurrente si la case correspondante a été cochée."""
    if not v.get("_create_recurring"):
        return 0
    r = v.get("_recurring") or {}
    rec = {
        "id":           str(uuid.uuid4()),
        "libelle":      tx_data.get("libelle", ""),
        "montant":      tx_data.get("montant", 0),
        "categorie":    tx_data.get("categorie", "Non classé"),
        "sous_cat":     tx_data.get("sous_cat", ""),
        "type":         tx_data.get("type", ""),
        "frequency":    r.get("frequency", "monthly"),
        "day_of_month": r.get("day_of_month", 1),
        "start_date":   r.get("start_date") or tx_data.get("date"),
        "end_date":     r.get("end_date"),
        "actif":        r.get("actif", 1),
    }
    db.insert_recurring(rec)
    freq_lbl = dict(FREQUENCIES).get(rec["frequency"], rec["frequency"])
    QMessageBox.information(parent, "Opération récurrente",
        f"Récurrence créée : « {rec['libelle']} » — {freq_lbl}.\n"
        f"Visible dans l'onglet 🔮 Prévisionnel.")
    return 0


def creer_regle(parent, db, v: dict) -> int:
    """Crée une règle si la case « Mémoriser » a été cochée. Rend le nombre
    d'opérations de l'historique recatégorisées par elle."""
    if not v.get("_create_rule"):
        return 0
    r = v.get("_rule") or {}
    pattern = (r.get("pattern") or "").strip()
    if len(pattern) < 2:
        QMessageBox.warning(parent, "Motif trop court",
            "La règle n'a pas été créée : son motif doit faire au moins "
            "2 caractères. L'opération, elle, est bien enregistrée.")
        return 0
    # La case Catégorie de la saisie s'ouvre vide depuis le 01/10/2026 :
    # une règle qui classerait en « Non classé » ne servirait à rien.
    if v.get("categorie", "") in ("", "Non classé"):
        QMessageBox.warning(parent, "Catégorie manquante",
            "La règle n'a pas été créée : choisissez la catégorie qu'elle "
            "doit donner. L'opération, elle, est bien enregistrée.")
        return 0
    # Si une règle au même motif (et même filtre montant) existe : on la
    # met à jour.
    amt = r.get("amount")
    existing = None
    for rr in db.list_rules():
        if (rr["pattern"].lower() == pattern.lower()
                and ((rr["amount"] is None and amt is None)
                     or (rr["amount"] is not None and amt is not None
                         and abs(rr["amount"] - amt) < 0.005))):
            existing = dict(rr)
            break
    # La règle hérite du sens de l'opération d'origine : une dépense crée
    # une règle « débit seulement » (un futur remboursement du même
    # commerçant ne sera donc pas reclassé en dépense), et inversement.
    m = v.get("montant")
    rule_data = {
        "pattern":      pattern,
        "amount":       amt,
        "sens":         "" if m is None else ("credit" if m > 0 else "debit"),
        "categorie":    v.get("categorie", ""),
        "sous_cat":     v.get("sous_cat", ""),
        "no_overwrite": r.get("no_overwrite", 0),
    }
    if existing:
        db.update_rule(existing["id"], rule_data)
        QMessageBox.information(parent, "Règle mise à jour",
            f"La règle « {pattern} » classe désormais en « {v.get('categorie')} ».")
    else:
        rule_data["id"] = str(uuid.uuid4())
        rule_data["created_at"] = date.today().isoformat()
        db.insert_rule(rule_data)
        QMessageBox.information(parent, "Règle créée",
            f"Nouvelle règle : les libellés qui contiennent « {pattern} » "
            f"seront classés en « {v.get('categorie')} ».")
    # Appliquer SEULEMENT cette règle aux opérations de l'historique qui
    # lui correspondent (avant : toutes les règles étaient rejouées sur
    # toute la base, ce qui pouvait défaire des catégories corrigées à la
    # main sans rapport avec la règle qu'on vient de créer).
    cible = [dict(rr) for rr in db.list_rules()
             if rr["pattern"].lower() == pattern.lower()]
    a_changer = []
    # Les opérations ventilées entre plusieurs catégories ne sont pas
    # reclassées : leurs parts ont été réparties à la main.
    ventilees = db.ids_ventilees()
    for tx in (dict(t) for t in db.list_tx()):
        if tx["id"] in ventilees:
            continue
        ok, fields = apply_rules_to_tx(tx, cible)
        if ok and (fields.get("categorie") != tx.get("categorie")
                   or fields.get("sous_cat") != tx.get("sous_cat")):
            a_changer.append((tx, fields))
    if not a_changer:
        return 0

    # Rien n'est modifié sans accord : ces changements ne sont pas annulables.
    deja_classees = sorted({t.get("categorie") for t, _f in a_changer
                            if t.get("categorie") not in ("", "Non classé")})
    n = len(a_changer)
    msg = (f"{pluriel(n, 'opération', 'opérations')} de l'historique "
           f"{accorde(n, 'correspond', 'correspondent')} à "
           f"cette règle et {accorde(n, 'passerait', 'passeraient')} "
           f"en « {v.get('categorie')} ».")
    if deja_classees:
        msg += ("\n\n⚠ Dont des opérations déjà classées : "
                + ", ".join(f"« {c} »" for c in deja_classees[:6])
                + ("…" if len(deja_classees) > 6 else "")
                + "\nLeur catégorie actuelle sera remplacée.")
    msg += "\n\nAppliquer la règle à l'historique ?"
    if not confirmer(parent, "Appliquer la règle", msg,
                     action="Appliquer la règle", garder="Ne pas appliquer"):
        return 0

    with db.batch():
        for tx, fields in a_changer:
            db.update_tx(tx["id"], fields)
    return n
