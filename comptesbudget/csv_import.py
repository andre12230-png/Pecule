"""Import des relevés bancaires au format CSV (BPCE / CM / CA)."""
import csv
import io
import json
import math
import re
from calendar import monthrange
from collections import Counter
from datetime import date, timedelta
from typing import NamedTuple, Optional

from .utils import (canonical_cat, deaccent, est_paiement_carte, fmt_euro,
                    suggest_category)
from .labels import build_libelle_profiles, clean_libelle, sans_prefixe_wero
from .recurring import _meme_operation, _recurring_norm_label
from .rules import apply_rules_to_tx
from .database import Database
from .constants import type_enregistre


class _Compteurs(NamedTuple):
    importees: int      # nouvelles lignes enregistrées
    doublons: int       # lignes du relevé déjà présentes, ignorées
    illisibles: int     # lignes écartées : date ou montant impossible à lire
    pointees: int       # opérations déjà en base pointées d'après le relevé
    recaps: int         # récapitulatifs de débit différé écartés
    rapprochees: int    # échéances prévues rattachées à leur ligne réelle


class ResultatImport(_Compteurs):
    """Compte rendu d'un import, pour le message affiché à l'utilisateur.

    Les six compteurs restent un tuple de six nombres, comme avant. Les lignes
    écartées, décrites telles qu'écrites dans le fichier avec leur motif
    (audit du 04-11-2026, U04), sont rangées à côté, dans `rejets` : ce n'est
    pas un septième compteur, et rien de ce qui lit les six ne change."""

    rejets: tuple = ()
    # Lignes dont un montant à trois chiffres après le séparateur a été lu
    # comme des milliers (« 1,250 » → 1 250 €) : importées, mais à vérifier
    # (analyse critique du 25-11-2026). Même forme que `rejets`.
    milliers: tuple = ()

    def __new__(cls, *compteurs, rejets=(), milliers=()):
        resultat = super().__new__(cls, *compteurs)
        resultat.rejets = tuple(rejets)
        resultat.milliers = tuple(milliers)
        return resultat

    def avec_rejets_lecture(self, illisibles: int, rejets,
                            milliers=()) -> "ResultatImport":
        """Ajoute les lignes écartées (et celles lues en milliers) dès la
        lecture du fichier (OFX, QIF), avant le traitement commun."""
        return ResultatImport(
            self.importees, self.doublons, self.illisibles + illisibles,
            self.pointees, self.recaps, self.rapprochees,
            rejets=tuple(rejets) + self.rejets,
            milliers=tuple(milliers) + self.milliers)

def lu_en_milliers(s: str) -> bool:
    """Vrai si `lire_montant` lit ce montant comme des milliers alors qu'il
    pourrait s'agir de décimales : un seul séparateur, suivi d'exactement
    trois chiffres (« 1,250 » → 1 250 €, et non 1,25 €).

    La règle de lecture ne change pas (« 1.250 » veut souvent dire 1 250 €),
    mais l'import le signale pour que l'utilisateur vérifie (analyse
    critique du 25-11-2026). « 1.250.000 » ou « 1.250,00 », sans ambiguïté,
    ne sont pas signalés."""
    if not s:
        return False
    t = re.sub(r"[\s\xa0 €]", "", s).replace("−", "-")
    t = t.strip("()").strip("+-")
    if t.count(".") + t.count(",") != 1:
        return False
    entier, _sep, decimales = t.replace(",", ".").partition(".")
    return entier.isdigit() and decimales.isdigit() and len(decimales) == 3


def lire_montant(s: str) -> Optional[float]:
    """Lit un montant, qu'il soit écrit à la française ou à l'anglaise.

    Un relevé ne dit nulle part quel séparateur décimal il emploie : un
    tableur français écrit « -1.234,56 », un logiciel américain
    « -1,234.56 ». Trois règles suffisent à trancher :

      - si le texte contient les DEUX séparateurs, le dernier des deux est
        le séparateur décimal (« 1.234,56 » → 1234,56) ;
      - s'il n'en contient qu'un, suivi d'exactement trois chiffres, c'est
        un séparateur de milliers (« 1,234 » → 1234) : aucun relevé
        bancaire n'affiche trois décimales ;
      - sinon c'est le séparateur décimal (« 45,30 » → 45,30).

    Les espaces (y compris insécables), le symbole € et le signe + sont
    ignorés ; les montants entre parenthèses sont négatifs (convention
    comptable de certains exports). Retourne None si c'est illisible.

    Écrite d'abord pour le QIF ; l'import CSV s'en sert aussi depuis
    l'audit du 23/09/2026, où « 1.234,56 » et « -650,00 € » y étaient
    rejetés."""
    if s is None:
        return None
    t = re.sub(r"[\s\xa0 €]", "", s)
    if not t:
        return None
    # Le signe moins d'un tableur (« − », U+2212) vaut le tiret ; un signe
    # placé APRÈS le nombre (« 12,50- », certains exports) aussi. Les deux
    # étaient refusés (audit du 08/10/2026).
    t = t.replace("−", "-")
    if t.endswith("-") and not t.startswith("-"):
        t = "-" + t[:-1]
    negatif = t.startswith("-") or (t.startswith("(") and t.endswith(")"))
    t = t.strip("()").lstrip("+-").strip()
    if not t:
        return None

    dernier_point = t.rfind(".")
    derniere_virgule = t.rfind(",")
    sep = max(dernier_point, derniere_virgule)
    if sep >= 0 and (dernier_point < 0 or derniere_virgule < 0):
        # Un seul type de séparateur : trois chiffres derrière = milliers.
        if len(t) - sep - 1 == 3:
            sep = -1

    if sep >= 0:
        entier = re.sub(r"[.,]", "", t[:sep])
        decimales = t[sep + 1:]
    else:
        entier = re.sub(r"[.,]", "", t)
        decimales = ""
    if (entier and not entier.isdigit()) or (decimales and not decimales.isdigit()):
        return None
    valeur = float(f"{entier or '0'}.{decimales or '0'}")
    # Des centaines de chiffres deviennent « l'infini », qui rendait tous
    # les totaux inutilisables : la ligne est illisible (audit du
    # 04-11-2026, T04).
    if not math.isfinite(valeur):
        return None
    return -valeur if negatif else valeur


def _parse_amount_checked(s: str) -> tuple[float, bool]:
    """Analyse un montant de relevé. Renvoie (montant, lisible) : un champ
    vide est lisible (montant 0) ; un texte non vide impossible à
    interpréter renvoie (0.0, False), pour que l'appelant puisse le signaler
    au lieu d'enregistrer silencieusement 0 €."""
    if not s or not s.strip():
        return 0.0, True
    montant = lire_montant(s)
    if montant is None:
        return 0.0, False
    return montant, True


def parse_french_amount(s: str) -> float:
    return _parse_amount_checked(s)[0]


def parse_french_date(s: str) -> Optional[str]:
    if not s:
        return None
    s = s.strip()
    # Jour et mois sur un ou deux chiffres, année sur quatre ou deux : un
    # relevé réenregistré dans un tableur devient souvent « 5/9/2026 » ou
    # « 05/09/26 ». Ces lignes étaient écartées sans un mot.
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4}|\d{2})$", s)
    if not m:
        return None
    jour, mois, annee = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if len(m.group(3)) == 2:
        # Même convention que le QIF : 00 à 69 → 2000 et plus, 70 à 99 →
        # 1900 et plus. « 05/09/99 » devenait le 5 septembre 2099, hors de
        # toutes les périodes (audit du 14/10/2026, A06).
        annee += 2000 if annee < 70 else 1900
    try:
        # Une date impossible (31/02) est illisible, pas enregistrée telle quelle.
        return date(annee, mois, jour).isoformat()
    except ValueError:
        return None


def _tx_identity(date_iso: str, montant, reference: str, libelle: str) -> str:
    """Clé d'identité stable d'une opération, **indépendante de sa position**
    dans le fichier : référence bancaire si présente, sinon libellé normalisé.
    Sert de base à l'ID. ATTENTION : pour DÉTECTER les doublons, cette clé ne
    suffit pas (cf. _identity_libelle) — une opération saisie à la main n'a
    pas de référence alors que le relevé en a une."""
    ident = (reference or "").strip() or clean_libelle(libelle)
    return f"{date_iso}|{float(montant or 0):.2f}|{ident}"


def _identity_libelle(date_iso: str, montant, libelle: str) -> str:
    """Clé d'identité par libellé nettoyé — calculable pour TOUTE opération,
    qu'elle vienne d'un relevé (libellé brut « CAISSE COMP ») ou d'une saisie
    manuelle / harmonisation (« Caisse Comp ») : clean_libelle unifie les deux.

    Sans majuscules ni accents (deaccent) : clean_libelle garde un sigle court
    en capitales seulement s'il l'était (« SFX » mais « Sfx »), et une
    harmonisation peut ajouter des accents. Une opération renommée n'était
    alors plus reconnue : sa réimportation la doublait, ou échouait sur
    « UNIQUE constraint failed » (01/10/2026). N'influe que sur la détection
    des doublons : l'identifiant des opérations (_tx_identity) ne change pas."""
    return f"{date_iso}|{float(montant or 0):.2f}|{deaccent(clean_libelle(libelle))}"


def _cles_libelle(t: dict) -> set:
    """Les clés par libellé d'une opération DÉJÀ en base : celle de son
    libellé actuel ET celle du libellé d'origine de la banque (libelle_op).

    Une opération importée puis renommée (harmonisation, renommage en masse)
    ne change que son libellé ; à la réimportation de son relevé, la ligne
    porte encore le libellé d'origine. Sans cette seconde clé, l'opération
    n'était plus reconnue : doublée, ou import arrêté sur « UNIQUE
    constraint failed » (01/10/2026). Un ensemble : une opération jamais
    renommée ne compte qu'une fois."""
    d, m = t.get("date", ""), t.get("montant", 0)
    cles = {_identity_libelle(d, m, t.get("libelle", ""))}
    if (t.get("libelle_op") or "").strip():
        cles.add(_identity_libelle(d, m, t.get("libelle_op", "")))
    return cles


# Décalage toléré, en jours, entre une échéance saisie d'avance et son passage
# réel en banque : un prélèvement annoncé le 10 peut tomber le 12 (week-end,
# jour férié, délais interbancaires).
JOURS_TOLERANCE_ECHEANCE = 7


def _ecart_jours(a_iso: str, b_iso: str) -> Optional[int]:
    """Nombre de jours entre deux dates ISO, ou None si l'une est illisible."""
    try:
        return abs((date.fromisoformat(a_iso[:10])
                    - date.fromisoformat(b_iso[:10])).days)
    except (TypeError, ValueError):
        return None


# Écart toléré, en jours, entre une saisie à la main et sa ligne du relevé
# (trouver_saisie_decalee). Plus court que pour une échéance prévue : la
# saisie peut être un vrai achat distinct.
JOURS_TOLERANCE_SAISIE = 4


def trouver_saisie_decalee(saisies: list[dict], d_iso: str, montant: float,
                           lignes_du_releve: list,
                           tolerance: int = JOURS_TOLERANCE_SAISIE
                           ) -> Optional[dict]:
    """Saisie à la main que cette ligne du relevé confirme, passée à la
    banque un autre jour (06-11-2026).

    Seulement s'il n'y a aucun doute : même montant au centime, de 1 à
    `tolerance` jours d'écart, UNE seule saisie possible, et UNE seule ligne
    du relevé de ce montant autour de la saisie. Sinon None : mieux vaut un
    doublon visible (signalé au compte rendu) qu'une dépense avalée."""
    candidates = []
    for s in saisies:
        if s.get("_consommee"):
            continue
        if abs(float(s.get("montant", 0) or 0) - montant) > 0.005:
            continue
        ecart = _ecart_jours(s.get("date", ""), d_iso)
        if ecart is None or not 1 <= ecart <= tolerance:
            continue
        candidates.append(s)
    if len(candidates) != 1:
        return None
    saisie = candidates[0]
    lignes = [1 for d, m in lignes_du_releve
              if abs(m - montant) <= 0.005
              and (_ecart_jours(d, saisie.get("date", "")) or 0) <= tolerance]
    return saisie if len(lignes) == 1 else None


def trouver_echeance_prevue(prevues: list[dict], d_iso: str, montant: float,
                            libelle: str,
                            tolerance: int = JOURS_TOLERANCE_ECHEANCE) -> Optional[dict]:
    """Échéance saisie d'avance que cette ligne du relevé vient confirmer.

    Deux façons de se reconnaître, la première étant prioritaire :

      1. **même montant** au centime près, à quelques jours près — le libellé
         de la banque est souvent méconnaissable (« PRETIS » arrive en
         « PRLV SEPA PRETIS 1234567 ») ;
      2. **libellé compatible** et même sens, à quelques jours près — pour les
         échéances dont le montant varie d'un mois à l'autre (électricité,
         téléphone). Une échéance réservée à une ligne de son montant exact
         (voir reserver_echeances_exactes) n'est pas prise ainsi.

    À égalité, la plus proche en date l'emporte. Retourne None si rien ne
    correspond : mieux vaut un doublon visible qu'une dépense avalée."""
    cle_csv = _recurring_norm_label(libelle)
    candidates = []
    for p in prevues:
        if p.get("_consommee"):
            continue
        ecart = _ecart_jours(d_iso, p.get("date", ""))
        if ecart is None or ecart > tolerance:
            continue
        m_prev = float(p.get("montant", 0) or 0)
        if abs(m_prev - float(montant or 0)) < 0.005:
            rang = 0
        elif (not p.get("_reservee")
              and (m_prev >= 0) == (float(montant or 0) >= 0) and cle_csv
              and _meme_operation(_recurring_norm_label(p.get("libelle", "")),
                                  cle_csv)):
            rang = 1
        else:
            continue
        candidates.append((rang, ecart, p))
    if not candidates:
        return None
    candidates.sort(key=lambda c: (c[0], c[1]))
    return candidates[0][2]


def reserver_echeances_exactes(prevues: list[dict], lignes: list[tuple],
                               tolerance: int = JOURS_TOLERANCE_ECHEANCE) -> None:
    """Réserve chaque échéance dont le montant exact figure au relevé.

    `lignes` donne la date et le montant de chaque ligne du relevé. Sans cette
    réserve, une ligne du même émetteur mais d'un autre montant, placée avant
    dans le fichier, prenait l'échéance au libellé : la ligne au montant exact
    en prenait alors une autre, et les catégories se croisaient sans un mot
    (cas réel du 02/11/2026, trois virements du même émetteur)."""
    for d_iso, montant in lignes:
        libres = []
        for p in prevues:
            ecart = _ecart_jours(d_iso, p.get("date", ""))
            if (not p.get("_reservee") and ecart is not None
                    and ecart <= tolerance
                    and abs(float(p.get("montant", 0) or 0)
                            - float(montant or 0)) < 0.005):
                libres.append((ecart, id(p), p))
        if libres:
            min(libres)[2]["_reservee"] = True


# Libellés des lignes RÉCAPITULATIVES du débit différé de la carte. Le jour du
# prélèvement, la banque ajoute au relevé du compte une ligne qui totalise tous
# les achats carte du mois (« DEBIT DIFFERE N° ...1234 » / « CUMUL DES DEBITS
# DIFFERES ») — alors que ces mêmes achats y figurent déjà un par un. L'importer
# ferait compter deux fois les mêmes dépenses : ces lignes sont écartées dès la
# lecture du fichier (demande de l'utilisateur du 05/08/2026).
MOTIFS_RECAP_DEBIT_DIFFERE = ("debit differe", "debits differes",
                              "depenses carte")

# Ces mots-là désignent un FRAIS de la banque, jamais un récapitulatif. La
# cotisation annuelle de la carte s'intitule « Fourniture d'une carte de débit
# International à débit différé » : elle contient donc, par accident, un motif
# de la liste ci-dessus. Sans cette exception, ce vrai débit disparaissait du
# relevé (la cotisation perdue sur un relevé Crédit Agricole, le 16/09/2026).
# « frais », « commission » et « retard » (intérêts de retard) ajoutés le
# 01-12-2026 : un frais de la banque qui cite le débit différé (« FRAIS …
# DEBIT DIFFERE ») était, lui aussi, écarté sans un mot. Aucun récapitulatif
# connu ne contient ces mots.
MOTIFS_JAMAIS_RECAP = ("cotisation", "fourniture", "frais", "commission",
                       "retard")


def est_recap_debit_differe(libelle: str) -> bool:
    """Vrai si ce libellé de relevé est un récapitulatif de débit différé
    (cf. le commentaire ci-dessus). Comparaison sans accents ni majuscules,
    pour reconnaître aussi bien « DEBIT DIFFERE » que « Débit différé »."""
    lb = deaccent(libelle or "")
    if any(m in lb for m in MOTIFS_JAMAIS_RECAP):
        return False
    return any(m in lb for m in MOTIFS_RECAP_DEBIT_DIFFERE)


def _aplatir(cellule: str) -> str:
    """Ramène une cellule sur UNE seule ligne : retours à la ligne et suites
    d'espaces deviennent un espace simple."""
    return re.sub(r"\s+", " ", cellule or "").strip()


# Combien des lignes d'un libellé multiligne portent le SENS de l'opération.
# Le Crédit Agricole écrit d'abord la nature (« Prélèvement »), puis le tiers
# (« SFR - SFR - SFR Prlvt SEPA… ») ; les lignes suivantes ne sont que des
# références SEPA (identifiant du créancier, numéro de mandat) — à conserver,
# mais illisibles au milieu d'une liste d'opérations.
LIGNES_UTILES_LIBELLE = 2


def _decouper_libelle(brut: str) -> tuple[str, str]:
    """Sépare un libellé de relevé en (libellé lisible, références).

    La plupart des banques tiennent sur une seule ligne : le libellé revient
    tel quel et les références sont vides. Le Crédit Agricole, lui, écrit son
    libellé sur plusieurs lignes entre guillemets."""
    morceaux = [m for m in (brut or "").splitlines() if m.strip()]
    if not morceaux:
        return "", ""
    libelle = _aplatir(" ".join(morceaux[:LIGNES_UTILES_LIBELLE]))
    return libelle, _aplatir(" ".join(morceaux[LIGNES_UTILES_LIBELLE:]))


# ── Crédit Agricole : les achats carte et le lot annoncé ──────────────────
#
# Le bas du relevé détaille les achats carte, lot par lot, chaque lot sous une
# ligne « Encours débité le 31 août 2026 ». Ces achats n'ont pas de colonne
# Type : sans ce repère, rien ne dit que ce sont des paiements par carte, ni
# quand la banque les a prélevés. Le haut du relevé annonce le lot suivant
# (« Encours sur 1 carte(s) débité(s) en septembre; 764,10 € »), sans en
# donner le détail.

TYPE_CARTE = "Carte bancaire"

MOIS_FR = {"janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5,
           "juin": 6, "juillet": 7, "aout": 8, "septembre": 9,
           "octobre": 10, "novembre": 11, "decembre": 12}

_RE_LOT_DEBITE = re.compile(r"encours debite le (\d{1,2}) (\w+) (\d{4})")
_RE_LOT_ANNONCE = re.compile(
    r"encours sur \d+ carte\(s\) debite\(s\) en (\w+)\s*;\s*([-\d\s.,]+)")
_RE_DATE_RELEVE = re.compile(r"(?:solde au|telechargement du) (\d{2}/\d{2}/\d{4})")


def _date_lot_debite(cellule: str) -> Optional[str]:
    """« Encours débité le 31 août 2026 » → « 2026-08-31 », sinon None."""
    m = _RE_LOT_DEBITE.search(deaccent(_aplatir(cellule)))
    if not m or m.group(2) not in MOIS_FR:
        return None
    try:
        return date(int(m.group(3)), MOIS_FR[m.group(2)],
                    int(m.group(1))).isoformat()
    except ValueError:
        return None


def _dernier_jour_ouvre(an: int, mois: int) -> date:
    """Dernier jour du mois qui ne tombe ni un samedi ni un dimanche : c'est
    le jour où le Crédit Agricole prélève le lot (vu sur huit mois de relevé :
    le 27/02/2026 et le 29/05/2026 étaient des vendredis)."""
    j = date(an, mois, monthrange(an, mois)[1])
    while j.weekday() >= 5:
        j -= timedelta(days=1)
    return j


def lire_lot_annonce(texte: str) -> Optional[dict]:
    """Lot carte annoncé en tête d'un relevé Crédit Agricole, ou None.

    Retourne {"montant": -764.10, "debit": "2026-09-30",
    "releve": "2026-09-15"} : le montant en négatif (c'est une dépense), le
    jour probable du prélèvement, et la date du relevé."""
    plat = deaccent(texte or "")
    m = _RE_LOT_ANNONCE.search(plat)
    d = _RE_DATE_RELEVE.search(plat)
    if not m or not d or m.group(1) not in MOIS_FR:
        return None
    montant, lisible = _parse_amount_checked(m.group(2))
    releve = parse_french_date(d.group(1))
    if not lisible or not releve:
        return None
    an, mois_releve = int(releve[:4]), int(releve[5:7])
    mois = MOIS_FR[m.group(1)]
    if mois < mois_releve:          # « débité en janvier » sur un relevé de décembre
        an += 1
    return {"montant": -abs(round(montant, 2)),
            "debit": _dernier_jour_ouvre(an, mois).isoformat(),
            "releve": releve}


def cle_encours_carte(compte_id: str) -> str:
    """Nom du réglage qui garde le lot carte annoncé pour ce compte (lu
    aussi par l'export, audit du 04-11-2026, T03)."""
    return f"encours_carte_annonce|{compte_id}"


def _cle_lot_annonce(db: Database) -> str:
    # Le lot appartient à un compte : un réglage par compte.
    return cle_encours_carte(db.compte_id)


def encours_carte_annonce(db: Database) -> Optional[dict]:
    """Lot carte annoncé par la banque au dernier import de ce compte, ou None."""
    brut = db.get_setting(_cle_lot_annonce(db), "")
    try:
        lot = json.loads(brut) if brut else None
    except ValueError:
        return None
    return lot if isinstance(lot, dict) and "montant" in lot else None


def decrire_rejet(date: str, montant: str, libelle: str, motif: str) -> str:
    """Une opération écartée, décrite telle qu'écrite dans le fichier :
    « le 6 sept ; -12,00 ; LIBRAIRIE : date illisible ». Assez pour la
    retrouver dans le relevé (audit du 04-11-2026, U04). Le libellé est
    raccourci : le compte rendu ne doit pas devenir illisible."""
    libelle = (libelle or "").strip()
    if len(libelle) > 60:
        libelle = libelle[:57] + "…"
    return (f"{date.strip() or '(sans date)'} ; "
            f"{montant.strip() or '(vide)'} ; "
            f"{libelle or '(sans libellé)'} : {motif}")


def _toutes_illisibles(n: int, format_: str) -> str:
    """Message d'un relevé QIF ou OFX dont aucune opération ne se lit : il
    dit combien il en contient, au lieu de laisser croire que ce n'est pas
    un relevé (audit du 08/10/2026)."""
    ops = "1 opération" if n == 1 else f"{n} opérations"
    return (f"ce fichier {format_} contient {ops}, mais aucune n'a une date "
            "et un montant lisibles : rien n'est importé. Le fichier est "
            "peut-être abîmé, ou d'un format que Pécule ne connaît pas encore. "
            "Essayez l'export CSV de votre banque, ou saisissez ces "
            "opérations à la main.")


def _decode_csv(raw: bytes) -> str:
    """Décode un relevé bancaire. L'UTF-8 est essayé d'abord : un fichier
    Windows-1252 contenant des accents n'est pratiquement jamais de l'UTF-8
    valide, donc si le décodage réussit c'est bien de l'UTF-8 (ou de l'ASCII
    pur, identique dans les deux cas). Sinon, Windows-1252 — l'encodage
    habituel des banques françaises — puis latin-1 en dernier recours
    (celui-ci ne peut pas échouer).

    Le « Texte Unicode » de Windows (UTF-16) se reconnaît à sa marque de
    tête, ou, sans elle, aux octets nuls entre les lettres : décodé en
    cp1252, il passait sans erreur mais illisible (« aucune ligne ne nomme
    les colonnes », audit du 08/10/2026)."""
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    debut = raw[:200]
    if debut and debut.count(b"\x00") > len(debut) // 4:
        return raw.decode("utf-16-be" if debut[0] == 0 else "utf-16-le")
    try:
        return raw.decode("utf-8-sig")   # « -sig » : ignore un éventuel BOM
    except UnicodeDecodeError:
        pass
    try:
        return raw.decode("cp1252")
    except UnicodeDecodeError:
        return raw.decode("latin-1")


# ──────────── Pourquoi ce relevé n'a-t-il rien donné ? ────────────
# Un import qui échoue vient presque toujours de la FORME du fichier, pas de
# son contenu. Plutôt qu'un « En-tête CSV introuvable » sec, on dit à
# l'utilisateur ce qu'il doit corriger. Les mêmes explications figurent sur
# la page « Mon relevé ne s'importe pas » du site.

AIDE_ENTETE = (
    "Ajoutez (ou renommez) la première ligne du fichier pour qu'elle nomme "
    "les colonnes ; le minimum tient en trois mots :\n\n"
    "    Date;Libelle;Montant\n\n"
    "Les accents et les majuscules n'ont pas d'importance, et vous pouvez "
    "garder vos autres colonnes.")

# Ajoutée sous le message quand un CSV ne donne rien (20/10/2026). Pécule a
# été écrit avec les relevés de quelques banques seulement ; un utilisateur
# dont l'import échoue écrit rarement. On lui demande la FORME du fichier
# (la ligne des titres), jamais son contenu.
INVITATION_FORMAT = (
    "Votre banque n'est peut-être pas encore connue de Pécule. Vous pouvez "
    "aider à l'ajouter : par « Votre avis » (bandeau de gauche, « Aide… »), indiquez le nom "
    "de votre banque et recopiez seulement la ligne des titres des colonnes "
    "de votre fichier (par exemple Date;Libellé;Débit;Crédit). N'envoyez "
    "ni montant, ni libellé d'opération, ni numéro de compte.")


def diagnostiquer_releve(texte: str) -> Optional[str]:
    """Explication en clair quand un relevé ne donne rien, sinon None.

    Trois causes couvrent la quasi-totalité des cas : le fichier est séparé
    par des virgules (export anglo-saxon), ses colonnes portent d'autres noms
    (« label », « description »…), ou ses dates ne s'écrivent pas jour,
    mois, année (2026-01-05) — auquel cas chaque ligne est écartée."""
    lignes = [ln for ln in texte.splitlines() if ln.strip()]
    if not lignes:
        return "Le fichier est vide."

    entete = None
    for ln in lignes:
        bas = deaccent(ln)
        if "date" in bas and "libelle" in bas:
            entete = ln
            break

    if entete is None:
        # Séparateur : plus de virgules que de points-virgules sur l'ensemble.
        echantillon = "\n".join(lignes[:20])
        if echantillon.count(",") > echantillon.count(";"):
            return ("Les colonnes de ce fichier sont séparées par des "
                    "virgules ; Pécule attend des points-virgules.\n\n"
                    "Ouvrez-le dans votre tableur, puis « Enregistrer sous » "
                    "en choisissant « CSV (séparateur : point-virgule) »."
                    "\n\n" + AIDE_ENTETE)
        return ("Aucune ligne de ce fichier ne nomme les colonnes « date » et "
                "« libellé » : Pécule ne peut pas deviner à quoi correspond "
                "chaque colonne.\n\n" + AIDE_ENTETE)

    # En-tête reconnue : reste le format des dates.
    colonnes = [deaccent(h) for h in entete.split(";")]
    i_date = next((i for i, h in enumerate(colonnes) if "date" in h), -1)
    exemples = []
    for ln in lignes[lignes.index(entete) + 1:]:
        cellules = ln.split(";")
        if 0 <= i_date < len(cellules):
            valeur = cellules[i_date].strip()
            if valeur:
                exemples.append(valeur)
        if len(exemples) >= 5:
            break
    if exemples and not any(parse_french_date(v) for v in exemples):
        return ("Les dates de ce relevé (« " + exemples[0] + " ») ne sont pas "
                "au format attendu : il faut une date à la française, jour "
                "puis mois puis année, par exemple 05/01/2026, 5/1/2026 ou "
                "05/01/26. L'écriture « année d'abord » (2026-01-05) n'est "
                "pas lue.\n\n"
                "Chaque ligne concernée est écartée, d'où un import à zéro "
                "opération. Corrigez le format des dates dans votre tableur "
                "avant de réenregistrer le fichier en CSV.")
    return None


def diagnostiquer_fichier(path: str) -> Optional[str]:
    """Même diagnostic que `diagnostiquer_releve`, à partir d'un fichier.
    Appelé quand un import s'est terminé sans lire la moindre opération."""
    try:
        with open(path, "rb") as f:
            return diagnostiquer_releve(_decode_csv(f.read()))
    except OSError:
        return None


# ──────────── Relevé sans ligne de titres ────────────
# LCL exporte un fichier « T_cpte_<guichet>_<compte>_du_…_au_….csv » qu'aucune
# ligne ne vient titrer (signalé par un utilisateur de LCL le 16/10/2026).
# L'ordre de ses colonnes est fixe :
#
#   date ; montant ; type ; compte ; libellé débit ; libellé crédit ; code ; catégorie
#
# Le libellé est dans la 5e colonne pour une dépense, dans la 6e pour une
# rentrée. La première et la dernière ligne donnent le solde du compte au début
# et à la fin de la période : seule la case « compte » y est remplie, ce ne
# sont pas des opérations.

# Nombre minimal de colonnes : jusqu'au libellé de crédit compris.
COLONNES_SANS_ENTETE = 6


def _ligne_de_solde(cellules: list[str]) -> bool:
    """Vrai pour la ligne de solde du début ou de la fin : date, solde, type
    VIDE, numéro de compte rempli, et plus rien après. LCL l'écrit parfois
    COURTE (quatre colonnes : « date;solde;;compte », constaté le
    18/11/2026), parfois complétée de points-virgules vides."""
    return (len(cellules) >= 4
            and not cellules[2].strip()
            and bool(cellules[3].strip())
            and not any(c.strip() for c in cellules[4:]))


def _forme_sans_entete(cellules: list[str]) -> bool:
    """Vrai si cette ligne a la forme du relevé sans titres : une date
    française, puis un montant lisible, et soit au moins six colonnes
    (opération), soit la forme d'une ligne de solde (voir ci-dessus)."""
    return ((len(cellules) >= COLONNES_SANS_ENTETE or _ligne_de_solde(cellules))
            and parse_french_date(cellules[0]) is not None
            and lire_montant(cellules[1]) is not None)


def releve_sans_entete_vers_csv(texte: str) -> Optional[str]:
    """Réécrit un relevé sans titres (cf. ci-dessus) sous la forme d'un CSV
    titré, pour qu'il passe par la mécanique d'import habituelle — comme le
    QIF (qif_import.qif_vers_csv). Retourne None si le fichier n'a pas
    EXACTEMENT cette forme à chaque ligne : mieux vaut refuser avec le message
    d'aide que deviner les colonnes d'un autre fichier."""
    lignes = [ln for ln in texte.splitlines() if ln.strip()]
    if not lignes:
        return None
    rangees = lire_rangees(lignes, ";")
    if not all(_forme_sans_entete(r) for r in rangees):
        return None

    tampon = io.StringIO()
    ecrivain = csv.writer(tampon, delimiter=";", lineterminator="\n")
    ecrivain.writerow(["Date", "Montant", "Type operation", "Libelle",
                       "Categorie", "Sous categorie"])
    operations = 0
    for r in rangees:
        if _ligne_de_solde(r):
            continue                      # ligne de solde, pas une opération
        type_op = r[2].strip()
        libelle = r[4].strip() or r[5].strip()
        # « Alimentation:Epicerie » : catégorie et sous-catégorie, comme
        # dans le QIF.
        brute = r[7].strip() if len(r) > 7 else ""
        cat, _, sous = brute.partition(":")
        ecrivain.writerow([r[0].strip(), r[1].strip(), type_op,
                           libelle or type_op, cat.strip(), sous.strip()])
        operations += 1
    return tampon.getvalue() if operations else None


# ──────────── Export des opérations de Qonto ────────────
# Qonto (banque en ligne) exporte un fichier dont aucune colonne ne contient
# « libellé » : le nom du marchand ou de l'émetteur est dans « Nom de la
# contrepartie ». Pécule le refusait (constat du 20/10/2026). Ses pièges :
#   - deux dates : celle de l'OPÉRATION, toujours remplie, et celle de la
#     VALEUR, vide tant que l'opération est « En cours » ;
#   - les dates portent une heure (« 2026-09-05 14:32:10 ») ;
#   - « Statut » : « Exécuté » (passée en banque) ou « En cours » ;
#   - le montant est « Montant total (TTC) », signé ; les colonnes de TVA,
#     « Débit », « Crédit » et « Solde » ne servent pas.
# Le fichier existe avec des titres français (export de l'appli) ou anglais
# (page d'aide de Qonto) : les deux sont reconnus. Le séparateur et le format
# des dates du CSV produit par Qonto ne sont pas documentés : point-virgule,
# virgule ou tabulation, dates « année d'abord » ou à la française, tout est
# accepté. Comme pour LCL, on réécrit le fichier en relevé ordinaire avant
# l'import habituel.

# Titres possibles de chaque colonne utile, sans accents ni majuscules.
# L'heure LOCALE passe avant l'UTC : c'est le jour vécu par l'utilisateur.
_QONTO_COLONNES = {
    "libelle": ["nom de la contrepartie", "counterparty name"],
    "montant": ["montant total (ttc)", "total amount (incl. vat)"],
    "date": ["date de l'operation (local)", "operation date (local)",
             "date de l'operation (utc)", "operation date (utc)"],
    "valeur": ["date de la valeur (local)", "settlement date (local)",
               "date de la valeur (utc)", "settlement date (utc)"],
    "statut": ["statut", "status"],
    "methode": ["methode de paiement", "payment method"],
    "reference": ["reference"],
    "note": ["note"],
}

# Statut d'une opération passée en banque : elle entre pointée. « En cours »
# (et tout statut inconnu) entre NON pointée — choix de l'auteur du 20/10/2026 :
# elle se voit tout de suite, et le prochain import la pointera une fois
# exécutée (même date d'opération, même montant, même libellé : c'est un
# doublon, que l'import pointe au lieu de le réimporter).
_QONTO_EXECUTEE = {"execute", "executee", "executed", "settled"}
# Opération refusée ou annulée : aucun argent n'a bougé, on ne l'importe pas.
_QONTO_ANNULEE = {"refuse", "refusee", "annule", "annulee", "declined",
                  "canceled", "cancelled", "reversed", "rejete", "rejetee"}

# Moyens de paiement de l'export anglais, traduits comme les écrit l'export
# français. Les autres valeurs passent telles quelles.
_QONTO_METHODES = {"card": "Carte", "transfer": "Virement",
                   "direct_debit": "Prélèvement", "check": "Chèque",
                   "subscription_fees": "Frais d'abonnement"}

_RE_DATE_ISO = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})")
_RE_DATE_FR = re.compile(r"^(\d{1,2})[/.-](\d{1,2})[/.-](\d{4}|\d{2})\b")


def _date_qonto(cellule: str) -> str:
    """« 2026-09-05 14:32:10 » ou « 05/09/2026 14:32 » → « 05/09/2026 »,
    l'écriture que lit parse_french_date. Une case vide ou illisible est
    rendue telle quelle : l'import la comptera comme illisible."""
    s = (cellule or "").strip()
    m = _RE_DATE_ISO.match(s)
    if m:
        return f"{int(m.group(3)):02d}/{int(m.group(2)):02d}/{m.group(1)}"
    m = _RE_DATE_FR.match(s)
    if m:
        return f"{m.group(1)}/{m.group(2)}/{m.group(3)}"
    return s


def _colonnes_qonto(titres: list[str]) -> Optional[dict]:
    """Position de chaque colonne utile, ou None si ce n'est pas un export
    Qonto (il faut au moins le libellé, le montant et la date d'opération)."""
    noms = [deaccent(t).replace("’", "'").replace("\xa0", " ")
            for t in titres]
    positions = {}
    for cle, candidats in _QONTO_COLONNES.items():
        # Le premier candidat présent l'emporte (heure locale avant UTC).
        positions[cle] = next((noms.index(c) for c in candidats if c in noms),
                              -1)
    if min(positions["libelle"], positions["montant"], positions["date"]) < 0:
        return None
    return positions


def releve_qonto_vers_csv(texte: str) -> Optional[str]:
    """Réécrit un export Qonto (cf. ci-dessus) sous la forme d'un relevé
    titré que lit import_csv_text. Retourne None si ce n'est pas un export
    Qonto."""
    lignes = [ln for ln in texte.splitlines() if ln.strip()]
    if not lignes:
        return None
    # Le séparateur est celui qui fait apparaître les colonnes de Qonto dans
    # la première ligne.
    for sep in (";", ",", "\t"):
        rangees = lire_rangees(lignes, sep)
        pos = _colonnes_qonto(rangees[0])
        if pos is not None:
            break
    else:
        return None

    def case(r: list[str], cle: str) -> str:
        i = pos[cle]
        return r[i].strip() if 0 <= i < len(r) else ""

    tampon = io.StringIO()
    ecrivain = csv.writer(tampon, delimiter=";", lineterminator="\n")
    # « Pointage operation » : « x » = passée en banque (cf. import_csv_text).
    ecrivain.writerow(["Date", "Date de valeur", "Libelle", "Montant",
                       "Type operation", "Informations",
                       "Pointage operation"])
    for r in rangees[1:]:
        statut = deaccent(case(r, "statut"))
        if statut in _QONTO_ANNULEE:
            continue
        # Sans colonne de statut, toutes les lignes sont réputées passées,
        # comme dans tout relevé sans colonne de pointage.
        passee = pos["statut"] < 0 or statut in _QONTO_EXECUTEE
        methode = case(r, "methode")
        methode = _QONTO_METHODES.get(methode.lower(), methode)
        info = " ".join(x for x in (case(r, "reference"), case(r, "note"))
                        if x)
        ecrivain.writerow([_date_qonto(case(r, "date")),
                           _date_qonto(case(r, "valeur")),
                           case(r, "libelle"), case(r, "montant"),
                           methode, info, "x" if passee else ""])
    return tampon.getvalue()


# ──────────── Découpage des lignes en cases ────────────
# Une case qui n'est qu'une date, avec ou sans l'heure.
_RE_CASE_DATE = re.compile(
    r"^(\d{4}-\d{1,2}-\d{1,2}|\d{1,2}[/.-]\d{1,2}[/.-](\d{4}|\d{2}))"
    r"([ T]\d{1,2}:\d{2}(:\d{2})?)?$")


def _guillemet_ouvert(ligne: str, dedans: bool, separateur: str) -> bool:
    """Vrai si, à la fin de cette ligne, on est encore à l'intérieur d'une
    case entre guillemets. `dedans` : l'était-on déjà à son début ? Mêmes
    règles que le module csv : un guillemet n'ouvre une case qu'à son début,
    et un guillemet doublé est un caractère comme un autre."""
    debut_de_case = True
    i = 0
    while i < len(ligne):
        c = ligne[i]
        if dedans:
            if c == '"':
                if ligne[i + 1:i + 2] == '"':
                    i += 1
                else:
                    dedans = False
            debut_de_case = False
        else:
            if c == '"' and debut_de_case:
                dedans = True
            debut_de_case = c == separateur
        i += 1
    return dedans


def lire_rangees(lignes: list[str], separateur: str) -> list[list[str]]:
    """Les lignes d'un relevé, découpées en cases.

    Un libellé écrit sur plusieurs lignes entre guillemets — le cas du Crédit
    Agricole — reste une seule case, avec ses retours à la ligne. Mais un
    guillemet jamais fermé avalait toutes les opérations suivantes dans cette
    case (audit du 27/12/2026, E5). On le reconnaît à ce qu'une nouvelle
    opération, avec sa date à sa place, commence à l'intérieur de la case, ou
    à ce que le fichier s'y termine : la ligne fautive est alors lue seule,
    sans tenir compte de ses guillemets."""
    rangees: list[list[str]] = []
    colonne_date = 0
    i = 0
    while i < len(lignes):
        fin = i + 1
        ouvert = _guillemet_ouvert(lignes[i], False, separateur)
        while ouvert and fin < len(lignes):
            cases = lignes[fin].split(separateur)
            if (rangees and len(cases) > colonne_date + 1
                    and _RE_CASE_DATE.match(
                        cases[colonne_date].strip().strip('"'))):
                break
            ouvert = _guillemet_ouvert(lignes[fin], True, separateur)
            fin += 1
        if ouvert:
            rangees.append([c.strip().strip('"')
                            for c in lignes[i].split(separateur)])
            i += 1
        else:
            rangees.append(next(csv.reader(
                io.StringIO("\n".join(lignes[i:fin])), delimiter=separateur)))
            i = fin
        if len(rangees) == 1:
            colonne_date = next((k for k, titre in enumerate(rangees[0])
                                 if "date" in deaccent(titre)), 0)
    return rangees


def import_csv(path: str, db: Database) -> ResultatImport:
    """Lit un CSV bancaire français et insère les transactions.
    Retourne un ResultatImport (cf. la description de ses six compteurs)."""
    with open(path, "rb") as f:
        return import_csv_text(_decode_csv(f.read()), db)


def import_csv_text(text: str, db: Database) -> ResultatImport:
    """Import proprement dit, à partir du CONTENU du relevé déjà décodé.

    Séparé de import_csv pour que l'import QIF (qif_import.py) réutilise
    exactement la même mécanique — doublons, règles, pointage automatique,
    rattachement des échéances prévues — après avoir traduit le fichier
    QIF en lignes de relevé."""
    lines = [l for l in text.splitlines() if l.strip()]
    # Trouver la ligne d'en-tête
    header_idx = None
    for i, line in enumerate(lines):
        low = deaccent(line)
        if "date" in low and ("libelle" in low or "libellé" in low.lower()):
            header_idx = i
            break
    if header_idx is None:
        # Export Qonto : le libellé s'appelle « Nom de la contrepartie ». On
        # le traduit en relevé ordinaire et on recommence.
        qonto = releve_qonto_vers_csv(text)
        if qonto is not None:
            return import_csv_text(qonto, db)
        # Relevé sans ligne de titres, d'une forme connue : on le réécrit
        # avec ses titres et on recommence (cf. releve_sans_entete_vers_csv).
        titre = releve_sans_entete_vers_csv(text)
        if titre is not None:
            return import_csv_text(titre, db)
        # Le diagnostic dit la cause probable ; à défaut, l'aide générale.
        raise ValueError(diagnostiquer_releve(text)
                         or ("En-tête introuvable." + "\n\n" + AIDE_ENTETE))

    # Un libellé écrit sur plusieurs lignes garde ses retours à la ligne, au
    # lieu d'être recollé bout à bout en un seul mot (« PrelevementSFR - SFR »).
    rows = lire_rangees(lines[header_idx:], ";")
    headers = [deaccent(_aplatir(h)) for h in rows[0]]

    def find_col(keywords: list[str]) -> int:
        for i, h in enumerate(headers):
            if all(k in h for k in keywords):
                return i
        return -1

    iDate = find_col(["date"])
    iDateVal = -1
    for i, h in enumerate(headers):
        if "valeur" in h:
            iDateVal = i
            break
    iLib = find_col(["libelle"])
    # Seconde colonne de libellé, plus détaillée (Caisse d'Épargne et autres
    # BPCE : « Libelle simplifie » puis « Libelle operation », qui écrit
    # « COM CB INT … » là où le premier dit « FRAIS BANCAIRES »). Le libellé
    # simplifié reste le libellé affiché ; le détail est rangé dans le
    # « libellé d'origine » (libelle_op), que lisent les règles et la
    # recherche. Il était perdu jusqu'au 05-11-2026.
    iLibDetail = -1
    for i, h in enumerate(headers):
        if i != iLib and "libelle" in h:
            iLibDetail = i
            break
    iMontant = find_col(["montant"])
    iDebit = find_col(["debit"])
    iCredit = find_col(["credit"])
    if iMontant < 0 and iDebit < 0 and iCredit < 0:
        # Sans colonne de montant, chaque ligne entrait à 0,00 € sans un mot
        # et le solde était faux (audit du 23/09/2026). On refuse l'import,
        # comme pour un en-tête introuvable, en citant les colonnes lues.
        trouvees = ", ".join(f"« {_aplatir(h).strip()} »"
                             for h in rows[0] if h.strip())
        raise ValueError(
            "Aucune colonne de ce relevé ne donne le montant des opérations "
            f"(colonnes trouvées : {trouvees}). Aucune opération n'a été "
            "importée.\n\n"
            "Pécule cherche une colonne nommée « Montant », ou deux colonnes "
            "« Débit » et « Crédit ». Renommez-la dans votre tableur, puis "
            "réenregistrez le fichier en CSV (séparateur : point-virgule).")
    iCat = find_col(["categorie"])
    iSub = find_col(["sous"])
    iRef = find_col(["reference"])
    iInfo = find_col(["informations"])
    iType = -1
    for i, h in enumerate(headers):
        if h in ("type", "type d'operation", "type operation"):
            iType = i
            break

    # Colonne « Pointage operation » de certaines banques (BPCE…) :
    # « x » = opération passée en banque, autre chose = en attente.
    iPtg = find_col(["pointage"])
    # La plupart des banques ne fournissent PAS cette colonne. Leur relevé ne
    # porte alors que des opérations déjà passées en banque : toutes sont donc
    # pointées, exactement comme celles venues d'un OFX. Sans cela, le « solde
    # bancaire réel » du Bilan — qui ne compte que les opérations pointées —
    # restait figé sur le solde de départ après l'import, et il fallait
    # pointer chaque ligne à la main.
    releve_sans_colonne_pointage = iPtg < 0

    def _date_et_montant(cols) -> tuple:
        """Date ISO et montant d'une ligne du relevé, sans rien enregistrer.
        Retourne (date_iso ou None, montant, lisible). Sert deux fois : au
        pré-comptage ci-dessous, puis à l'import proprement dit."""
        if not cols or iDate < 0 or iDate >= len(cols):
            return None, 0.0, True
        d_iso = parse_french_date(cols[iDate])
        if not d_iso:
            return None, 0.0, True
        # Une ligne datée dont toutes les cases de montant sont vides (« SOLDE
        # AU 30/06 ») n'est pas une opération : elle devenait une opération
        # de 0,00 €, pointée (audit du 08/10/2026). Elle compte parmi les
        # lignes non importées, signalées en fin d'import. Un « 0,00 » écrit,
        # lui, reste lu.
        cases = [cols[i] for i in (iMontant, iDebit, iCredit)
                 if 0 <= i < len(cols)]
        if not any(c.strip() for c in cases):
            return d_iso, 0.0, False
        if 0 <= iMontant < len(cols):
            montant, lisible = _parse_amount_checked(cols[iMontant])
        else:
            d, ok_d = _parse_amount_checked(cols[iDebit]) if 0 <= iDebit < len(cols) else (0.0, True)
            c, ok_c = _parse_amount_checked(cols[iCredit]) if 0 <= iCredit < len(cols) else (0.0, True)
            # Le débit est souvent saisi négatif
            if d > 0:
                d = -d
            montant = d + c
            lisible = ok_d and ok_c
        return d_iso, montant, lisible

    def _decrire_rejet(cols, motif: str) -> str:
        """« le 6 sept ; -12,00 ; LIBRAIRIE : date illisible » : la ligne
        telle qu'écrite dans le fichier, pour la retrouver (U04)."""
        def case(i):
            return _aplatir(cols[i]) if 0 <= i < len(cols) else ""
        montants = " / ".join(c for c in (case(iMontant), case(iDebit),
                                           case(iCredit)) if c)
        return decrire_rejet(case(iDate), montants, case(iLib), motif)

    def _date_illisible_avec_montant(cols) -> bool:
        """Vraie opération perdue : une date écrite mais illisible, sur une
        ligne qui porte un montant. Les lignes sans date (titres, lignes
        vides) ne sont pas concernées."""
        if not cols or not (0 <= iDate < len(cols)) or not cols[iDate].strip():
            return False
        return montant_ecrit(cols)

    def montant_ecrit(cols) -> bool:
        """Au moins une case de montant (montant, débit ou crédit) remplie."""
        return any(cols[i].strip() for i in (iMontant, iDebit, iCredit)
                   if 0 <= i < len(cols))

    def _libelle(cols) -> str:
        """Libellé lisible d'une ligne du relevé, sans ses références."""
        return _decouper_libelle(cols[iLib] if 0 <= iLib < len(cols) else "")[0]

    # Combien de lignes du RELEVÉ portent chaque couple date+montant ? Sert à
    # désamorcer le filet « saisie manuelle » plus bas quand il y a ambiguïté.
    # Les récapitulatifs de débit différé, jamais importés, en sont exclus.
    csv_par_dm: Counter = Counter()
    lignes_du_releve: list[tuple] = []
    for cols in rows[1:]:
        if est_recap_debit_differe(_libelle(cols)):
            continue
        d_iso, montant, lisible = _date_et_montant(cols)
        if d_iso and lisible:
            csv_par_dm[f"{d_iso}|{montant:.2f}"] += 1
            lignes_du_releve.append((d_iso, montant))

    rules = [dict(r) for r in db.list_rules()]
    # Archives comprises : masquée ou non, une opération archivée est dans
    # la base. L'ignorer faisait échouer le relevé entier sur son identifiant,
    # nouvelles lignes comprises (audit du 14/10/2026, A03).
    existing_tx = [dict(r) for r in db.list_tx_avec_archives()]
    par_id = {t["id"]: t for t in existing_tx}
    # Multiplicité des opérations déjà en base, sous DEUX clés d'identité :
    # par référence bancaire (quand la ligne en a une) ET par libellé nettoyé.
    # Correspondre à l'une OU l'autre suffit pour être un doublon — sinon une
    # opération saisie à la main (sans référence) est réimportée en double
    # depuis le relevé (bug du 11/07/2026), et inversement si la banque change
    # ses références d'un export à l'autre. Recalculé depuis les champs
    # stockés : valable même pour les imports des versions antérieures.
    existing_by_ref = Counter(
        _tx_identity(t.get("date", ""), t.get("montant", 0),
                     t.get("reference", ""), t.get("libelle", ""))
        for t in existing_tx if (t.get("reference") or "").strip())
    existing_by_lbl = Counter(
        k for t in existing_tx for k in _cles_libelle(t))
    # Troisième filet, réservé aux SAISIES MANUELLES (id sans « | », donc
    # UUID) : même date + même montant suffisent, quel que soit le libellé.
    # L'utilisateur nomme ses saisies à sa façon (« Omnishop ») alors que la
    # banque écrit autre chose (« CREDIPLUS ») — indétectable par libellé
    # (incident du 14/07/2026). Volontairement limité aux saisies manuelles :
    # entre deux opérations importées, deux achats distincts du même jour au
    # même montant restent bien deux opérations.
    existing_by_dm = Counter(
        f"{t.get('date', '')}|{float(t.get('montant', 0) or 0):.2f}"
        for t in existing_tx if "|" not in (t.get("id") or ""))
    # Lignes existantes indexées par les mêmes clés, pour pouvoir POINTER une
    # opération déjà en base quand la banque la marque passée (« x »).
    rows_by_ref: dict[str, list[dict]] = {}
    rows_by_lbl: dict[str, list[dict]] = {}
    rows_by_dm: dict[str, list[dict]] = {}
    for t in existing_tx:
        if (t.get("reference") or "").strip():
            k = _tx_identity(t.get("date", ""), t.get("montant", 0),
                             t.get("reference", ""), t.get("libelle", ""))
            rows_by_ref.setdefault(k, []).append(t)
        for k in _cles_libelle(t):
            rows_by_lbl.setdefault(k, []).append(t)
        if "|" not in (t.get("id") or ""):
            k = f"{t.get('date', '')}|{float(t.get('montant', 0) or 0):.2f}"
            rows_by_dm.setdefault(k, []).append(t)

    def _premiere_non_pointee(rows):
        for r in rows or []:
            if not r.get("pointee"):
                return r
        return None

    # Échéances saisies d'avance et encore en attente : elles seront
    # rattachées à leur ligne du relevé au lieu d'être doublonnées.
    prevues = [t for t in existing_tx if t.get("prevue") and not t.get("pointee")]
    # Saisies à la main pas encore rattachées à une ligne de banque (ni
    # référence, ni identifiant d'import), hors carte : candidates au
    # rapprochement à quelques jours près (trouver_saisie_decalee).
    saisies_libres = [
        t for t in existing_tx
        if "|" not in (t.get("id") or "") and not t.get("prevue")
        and not (t.get("reference") or "").strip()
        and not est_paiement_carte(t.get("type"))
        and t.get("compte_id", db.compte_id) == db.compte_id]
    reserver_echeances_exactes(prevues, lignes_du_releve)
    # Noms de catégorie que la base emploie déjà : un fichier qui les porte
    # les garde tels quels (« Banque » ne devient pas « Banque et
    # assurances » pour qui s'en sert, contrôle du 16-12-2026).
    mes_categories = db.categories_utilisees_partout()
    # Profils habituels par libellé (indexés sur la forme nettoyée), pour
    # hériter de la catégorie/sous-catégorie d'un libellé déjà connu.
    profiles = build_libelle_profiles(existing_tx, key_fn=clean_libelle)

    seen: Counter = Counter()       # occurrences par clé d'ID (réf. ou libellé)
    seen_lbl: Counter = Counter()   # occurrences par clé libellé (dédoublonnage)
    seen_dm: Counter = Counter()    # occurrences par clé date+montant (vs manuelles)
    imported = 0
    skipped = 0
    illisibles = 0   # lignes écartées : date ou montant impossible à lire
    rejets: list[str] = []   # leur description, pour les retrouver (U04)
    milliers: list[str] = []  # montants « 1,250 » lus 1 250 € : à vérifier
    pointees = 0    # opérations existantes pointées d'après le relevé
    recaps = 0       # récapitulatifs de débit différé écartés
    rapprochees = 0  # échéances prévues rattachées à leur ligne du relevé
    # Date du prélèvement du lot carte en cours de lecture (Crédit Agricole),
    # ou "" tant qu'on est dans les opérations du compte.
    lot_debite = ""
    for cols in rows[1:]:
        # « Encours débité le 31 août 2026 » : les lignes qui suivent sont les
        # achats carte de ce lot, prélevés ce jour-là.
        if cols and _date_lot_debite(cols[0]):
            lot_debite = _date_lot_debite(cols[0])
            continue
        # Récapitulatif du débit différé : jamais importé, il ferait doublon
        # avec les achats carte détaillés (cf. MOTIFS_RECAP_DEBIT_DIFFERE).
        if est_recap_debit_differe(_libelle(cols)):
            recaps += 1
            continue
        d_iso, montant, lisible = _date_et_montant(cols)
        if not d_iso:
            # Comptée et signalée comme un montant illisible, au lieu d'être
            # oubliée sans un mot.
            if _date_illisible_avec_montant(cols):
                illisibles += 1
                rejets.append(_decrire_rejet(cols, "date illisible"))
            continue
        dv_iso = parse_french_date(cols[iDateVal]) if iDateVal >= 0 and iDateVal < len(cols) else None
        libelle, refs_libelle = _decouper_libelle(
            cols[iLib] if 0 <= iLib < len(cols) else "")
        # Libellé détaillé de la seconde colonne, s'il dit autre chose ;
        # sinon le libellé d'origine reste le libellé simplifié, comme avant.
        detail = (_decouper_libelle(cols[iLibDetail])[0]
                  if 0 <= iLibDetail < len(cols) else "")
        libelle_origine = (detail if detail and detail != libelle
                           else libelle)
        ref =_aplatir(cols[iRef]) if 0 <= iRef < len(cols) else ""
        info = _aplatir(cols[iInfo]) if 0 <= iInfo < len(cols) else ""
        # Références SEPA que le Crédit Agricole range dans le libellé : elles
        # rejoignent « info », à côté de celles que d'autres banques donnent
        # dans une colonne à part.
        if refs_libelle:
            info = f"{info} {refs_libelle}".strip()
        tp = _aplatir(cols[iType]) if 0 <= iType < len(cols) else ""
        # « Chèque » écrit par la banque s'enregistre « Cheque », comme les
        # autres imports (voir type_enregistre).
        tp = type_enregistre(tp)
        if lot_debite:
            # Achat du détail d'un lot : payé par carte, et sorti du compte le
            # jour du prélèvement — c'est sa date de valeur.
            tp = tp or TYPE_CARTE
            dv_iso = dv_iso or lot_debite
        cat = _aplatir(cols[iCat]) if 0 <= iCat < len(cols) else ""
        sub = _aplatir(cols[iSub]) if 0 <= iSub < len(cols) else ""
        # « x » dans la colonne Pointage = la banque confirme le passage.
        # Faute de colonne, toute ligne du relevé est réputée passée.
        est_passee = (releve_sans_colonne_pointage
                      or (0 <= iPtg < len(cols)
                          and cols[iPtg].strip().lower() == "x"))

        # Normalisation catégorie
        if cat not in mes_categories:
            cat = canonical_cat(cat) or cat or "Non classé"

        # Le montant a déjà été lu par _date_et_montant (colonne unique, ou
        # débit/crédit séparés).
        if not lisible:
            # On n'importe PAS la ligne avec 0 € (donnée fausse invisible) :
            # elle est comptée et signalée à l'utilisateur en fin d'import.
            illisibles += 1
            rejets.append(_decrire_rejet(
                cols, "montant illisible" if montant_ecrit(cols)
                else "aucun montant"))
            continue

        # Montant à trois chiffres après le séparateur (« 1,250 ») : lu comme
        # des milliers. La ligne est importée, mais signalée dans le compte
        # rendu pour que l'utilisateur vérifie (analyse critique du 25-11).
        if any(lu_en_milliers(cols[i]) for i in (iMontant, iDebit, iCredit)
               if 0 <= i < len(cols)):
            milliers.append(_decrire_rejet(
                cols, f"lu comme {fmt_euro(montant)}"))

        # ID stable, indépendant de la position dans le fichier. Le suffixe
        # d'occurrence distingue d'éventuelles opérations réellement identiques
        # le même jour. Doublon si correspondance par référence OU par libellé
        # nettoyé (voir le commentaire des compteurs plus haut).
        ident = _tx_identity(d_iso, montant, ref, libelle)
        k_lbl = _identity_libelle(d_iso, montant, libelle)
        k_dm = f"{d_iso}|{float(montant or 0):.2f}"
        # Seconde clé par libellé, celle du libellé détaillé : une opération
        # importée avec son détail puis renommée ne garde que celui-ci
        # (libelle_op) ; sans cette clé, sa réimportation la doublait.
        k_det = _identity_libelle(d_iso, montant, libelle_origine)
        if k_det == k_lbl:
            k_det = None
        occ = seen[ident]
        occ_lbl = seen_lbl[k_lbl]
        occ_det = seen_lbl[k_det] if k_det else 0
        occ_dm = seen_dm[k_dm]
        seen[ident] += 1
        seen_lbl[k_lbl] += 1
        if k_det:
            seen_lbl[k_det] += 1
        seen_dm[k_dm] += 1
        # Le compte fait partie de l'identifiant : sans lui, le même relevé
        # importé dans deux comptes différents fabriquait deux fois le même ID
        # et l'import échouait en bloc sur « UNIQUE constraint failed »
        # (incident du 16/09/2026 : un relevé importé dans le mauvais compte,
        # puis dans le bon). Deux comptes d'une même banque suffisaient à le
        # déclencher. Les opérations déjà en base gardent leur ancien ID : rien
        # n'est à migrer, la détection des doublons ne s'appuyant jamais sur
        # l'ID mais sur les clés recalculées depuis les champs stockés.
        tx_id = f"{db.compte_id}|{ident}#{occ}"
        # Le filet « saisie manuelle » (même date + même montant) ne s'applique
        # que s'il n'y a AUCUNE ambiguïté : autant de lignes du relevé à cette
        # date et ce montant que de saisies manuelles à rapprocher. Sinon, on
        # ne peut pas savoir laquelle correspond, et écarter la première venue
        # ferait disparaître une vraie dépense du relevé (incident du
        # 31/07/2026 : une saisie « Café » -4,50 € masquait la boulangerie du
        # même jour au même montant). En cas d'ambiguïté on importe tout : un
        # doublon visible se corrige avec « 🔍 Chercher les doublons », une opération perdue
        # ne se voit pas.
        filet_manuel = (occ_dm < existing_by_dm[k_dm]
                        and csv_par_dm[k_dm] <= existing_by_dm[k_dm])
        est_doublon = (occ_lbl < existing_by_lbl[k_lbl]) or (
            bool(k_det) and occ_det < existing_by_lbl[k_det]) or (
            bool(ref.strip()) and occ < existing_by_ref[ident]) or filet_manuel
        if est_doublon:
            skipped += 1
            # On retrouve la ligne déjà en base pour la mettre à jour : la
            # banque confirme le passage (« x ») → on la pointe (jamais
            # l'inverse : un pointage manuel n'est pas retiré) ; et si c'était
            # une échéance saisie d'avance, elle cesse d'être une prévision
            # puisque le relevé la porte désormais.
            row = None
            if ref.strip():
                row = _premiere_non_pointee(rows_by_ref.get(ident))
            if row is None:
                row = _premiere_non_pointee(rows_by_lbl.get(k_lbl))
            if row is None and k_det:
                row = _premiere_non_pointee(rows_by_lbl.get(k_det))
            if row is None:
                row = _premiere_non_pointee(rows_by_dm.get(k_dm))
            if row is None and lot_debite:
                # Un achat carte déjà pointé peut encore avoir besoin d'être
                # réparé (voir plus bas) : on le cherche aussi parmi ceux-là.
                row = next((r for r in (rows_by_ref.get(ident, [])
                                        + rows_by_lbl.get(k_lbl, []))
                            if not est_paiement_carte(r.get("type"))), None)
            if row is not None:
                champs = {}
                if est_passee and not row.get("pointee"):
                    champs["pointee"] = 1
                if row.get("prevue"):
                    champs["prevue"] = 0
                # Achat carte importé avant que Pécule sache lire les lots du
                # Crédit Agricole : on lui rend son type et sa date de débit.
                if lot_debite and not est_paiement_carte(row.get("type")):
                    champs["type"] = tp
                    champs["date_valeur"] = dv_iso
                if champs:
                    db.update_tx(row["id"], champs)
                    row.update(champs)   # ne pas retraiter la même ligne
                    if "pointee" in champs:
                        pointees += 1
            continue

        # Même identifiant, mais ni la date ni le montant ne correspondent
        # plus : l'opération importée d'après cette ligne a été corrigée à
        # la main. C'est bien elle : on ne la recrée pas, la correction
        # reste. L'insertion échouait, et tout le fichier était refusé
        # (audit du 30/10/2026).
        corrigee = par_id.get(tx_id)
        if corrigee is not None:
            skipped += 1
            if est_passee and not corrigee.get("pointee"):
                db.update_tx(corrigee["id"], {"pointee": 1})
                corrigee["pointee"] = 1
                pointees += 1
            continue

        # Pas un doublon exact : cette ligne vient-elle confirmer une échéance
        # saisie d'avance ? Si oui, on complète celle-ci avec les informations
        # réelles de la banque au lieu d'ajouter une seconde ligne.
        attendue = trouver_echeance_prevue(prevues, d_iso, montant, libelle)
        if attendue is not None:
            champs = {
                "date":        d_iso,
                "date_valeur": dv_iso or d_iso,
                # Le libellé choisi par l'utilisateur est conservé (il est plus
                # lisible que celui de la banque) ; celui du relevé est rangé
                # dans libelle_op, qui existe pour ça.
                "libelle_op":  libelle_origine or attendue.get("libelle", ""),
                "reference":   ref,
                "info":        info,
                "montant":     montant,
                "pointee":     1 if est_passee else 0,
                "prevue":      0,
            }
            if tp:
                champs["type"] = tp
            # La catégorie du Prévisionnel prime : c'est celle que l'utilisateur
            # a choisie. On ne prend celle du relevé que si l'échéance n'était
            # pas classée.
            if (attendue.get("categorie") or "Non classé") == "Non classé":
                champs["categorie"] = cat
                champs["sous_cat"] = sub
            db.update_tx(attendue["id"], champs)
            attendue["_consommee"] = True
            attendue.update(champs)
            rapprochees += 1
            continue

        # Saisie à la main (échéance pointée d'avance, souvent) que la banque
        # a passée un autre jour : prévue le 4, pointée le 4, prélevée le 5.
        # Le filet « saisie manuelle » plus haut exige la même date ; ici, la
        # ligne du relevé complète la saisie au lieu d'entrer en double
        # (06-11-2026). Seulement sans aucun doute : voir
        # trouver_saisie_decalee.
        decalee = (None if (lot_debite or est_paiement_carte(tp))
                   else trouver_saisie_decalee(saisies_libres, d_iso, montant,
                                               lignes_du_releve))
        if decalee is not None:
            champs = {
                "date":        d_iso,
                "date_valeur": dv_iso or d_iso,
                # Libellé et catégorie de l'utilisateur gardés ; le texte de
                # la banque va dans le libellé d'origine.
                "libelle_op":  libelle_origine or decalee.get("libelle", ""),
                "reference":   ref,
                "info":        info,
                # Un pointage manuel n'est jamais retiré.
                "pointee":     1 if (est_passee or decalee.get("pointee")) else 0,
            }
            db.update_tx(decalee["id"], champs)
            decalee["_consommee"] = True
            decalee.update(champs)
            rapprochees += 1
            continue

        tx = {
            "id": tx_id,
            "date": d_iso,
            "date_valeur": dv_iso or d_iso,
            # Envoi Wero : on n'affiche que le nom du destinataire ; le
            # libellé de la banque reste entier dans libelle_op.
            "libelle": sans_prefixe_wero(libelle),
            "libelle_op": libelle_origine,
            "reference": ref,
            "type": tp,
            "categorie": cat,
            "sous_cat": sub,
            "info": info,
            "montant": montant,
            "pointee": 1 if est_passee else 0,
        }
        # Appliquer les règles
        modified, fields = apply_rules_to_tx(tx, rules)
        if modified:
            tx.update(fields)

        # Héritage du profil habituel du libellé (en complément des règles) :
        # ne comble que ce qui reste « Non classé », sans écraser la banque
        # ni les règles.
        prof = profiles.get(clean_libelle(libelle))
        if prof:
            if tx["categorie"] in ("", "Non classé") and prof["categorie"]:
                tx["categorie"] = prof["categorie"]
                if not tx["sous_cat"] and prof["sous_cat"]:
                    tx["sous_cat"] = prof["sous_cat"]
            elif (not tx["sous_cat"] and prof["sous_cat"]
                  and prof["categorie"] == tx["categorie"]):
                tx["sous_cat"] = prof["sous_cat"]

        # Dernier recours : les motifs intégrés (« carrefour » → Alimentation),
        # ceux-là mêmes qu'utilise le bouton « Harmoniser ». Ils ne passent
        # qu'APRÈS la catégorie de la banque, les règles de l'utilisateur et
        # l'habitude du libellé : ce qui est explicite l'emporte toujours sur
        # ce qui est deviné. Sans cela, le premier relevé d'un nouvel
        # utilisateur — sans règle ni historique — arrivait entièrement en
        # « Non classé », budgets et graphiques vides.
        if tx["categorie"] in ("", "Non classé"):
            devinee = suggest_category(libelle, tx["sous_cat"], tx["montant"])
            if devinee:
                tx["categorie"] = devinee

        db.insert_tx(tx)
        imported += 1

    # Lot carte annoncé en tête du relevé, sans détail : retenu pour le Bilan.
    # Un relevé qui ne l'annonce pas ne touche pas au dernier connu — un
    # simple export d'une autre banque ne doit pas l'effacer.
    lot = lire_lot_annonce(text)
    if lot:
        db.set_setting(_cle_lot_annonce(db), json.dumps(lot))

    return ResultatImport(imported, skipped, illisibles, pointees, recaps,
                          rapprochees, rejets=rejets, milliers=milliers)
