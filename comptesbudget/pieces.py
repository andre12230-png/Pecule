"""Pièces jointes : logique sans écran ni base (factures liées aux opérations).

Trois choses vivent ici :
- les règles sur les fichiers acceptés et leurs noms ;
- la lecture de la date et du montant dans le NOM d'un fichier de facture
  (ex. « Boutique_2026-03-01_120,00EUR.pdf ») ;
- la recherche de l'opération bancaire qui correspond à une facture.
Aucun PDF n'est ouvert ni analysé : on ne lit que le nom du fichier."""
from __future__ import annotations   # « dict | None » sous Python 3.9

import hashlib
import re
import unicodedata
from datetime import date, datetime
from pathlib import Path

# Formats acceptés : une facture est un PDF, ou une photo de ticket.
EXTENSIONS = (".pdf", ".png", ".jpg", ".jpeg")

# Une facture est émise avant le débit en banque (Amazon débite à l'expédition,
# parfois deux semaines plus tard) : on cherche l'opération de quelques jours
# avant la date de la facture jusqu'à un mois après.
JOURS_AVANT = 3
JOURS_APRES = 30

# La date s'écrit avec des tirets (2026-03-01) ou des soulignés (2026_03_01,
# vu le 16-12-2026 sur un fichier renommé à la main), le même séparateur
# deux fois : sans cela, le fichier était ignoré sans un mot.
_NOM = re.compile(
    r"(?P<an>\d{4})(?P<sep>[-_])(?P<mois>\d{2})(?P=sep)(?P<jour>\d{2})"
                                               # date de la facture
    r"(?:_\d{1,2}h\d{2})?"                     # heure éventuelle (tickets Lidl)
    r"_(?P<montant>\d+(?:[.,]\d{1,2})?)EUR",   # montant, virgule ou point
    re.IGNORECASE)


# ── Nom du magasin (décision de l'auteur du 08-12-2026) ─────────────
# Le début du nom du fichier, avant la date, dit souvent le magasin
# (« Leclerc_2026-11-03_45,20EUR.pdf »). Quand il le dit, seules les
# opérations dont le libellé contient ce nom sont proposées : une facture
# Leclerc ne va plus sur un prélèvement Verisure du même montant.

# Mots qui ne disent pas le magasin : un fichier « Facture_2026-… » garde le
# rapprochement par date et montant seuls.
MOTS_GENERIQUES = {
    "facture", "factures", "ticket", "tickets", "caisse", "recu", "recus",
    "invoice", "receipt", "commande", "achat", "achats", "bon", "scan",
    "document", "piece", "justificatif", "releve", "copie", "de", "du", "des",
    "la", "le", "les", "n",
}
# Mots trop courts pour être sûrs (« E » de E-Leclerc, « Q8 ») : ignorés.
LONGUEUR_MIN = 3
# Enseignes que certaines banques abrègent ou francisent dans le libellé.
EQUIVALENCES = {
    "amazon": ("amzn",),
    # « anthropic » ne commence pas « anthropique » (c ≠ q).
    "anthropic": ("anthropique",),
}


def _mots(texte) -> list[str]:
    """Mots en minuscules, sans accents, coupés sur tout ce qui n'est pas une
    lettre ou un chiffre (« E.LECLERC » → « e », « leclerc »)."""
    sans_accents = unicodedata.normalize("NFKD", str(texte))
    sans_accents = "".join(c for c in sans_accents
                           if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", sans_accents.lower())


def lire_magasin(nom: str):
    """Mots du magasin lus dans le nom d'un fichier de facture, ou None.

    Seul compte ce qui précède la date ; les mots génériques (« Facture »,
    « Ticket »…), les nombres et les mots de moins de trois lettres sont
    écartés. None : pas de filtre, le rapprochement se fait comme avant."""
    m = _NOM.search(str(nom))
    if not m:
        return None
    mots = [w for w in _mots(str(nom)[:m.start()])
            if len(w) >= LONGUEUR_MIN and not w.isdigit()
            and w not in MOTS_GENERIQUES]
    return mots or None


def libelle_du_magasin(op, magasin) -> bool:
    """L'opération porte-t-elle le nom du magasin ? Chaque mot du magasin doit
    commencer un mot du libellé affiché ou du libellé de la banque
    (« amazon » trouve « AMAZONPAYMENTS »). Sans magasin : toujours oui."""
    if not magasin:
        return True
    libelle = f"{_cle(op, 'libelle')} {_cle(op, 'libelle_op')}"
    mots_op = _mots(libelle)
    for w in magasin:
        formes = (w,) + EQUIVALENCES.get(w, ())
        if not any(m.startswith(f) for m in mots_op for f in formes):
            return False
    return True


def _cle(op, cle) -> str:
    """op[cle] pour un dict comme pour une ligne de base, ou ""."""
    try:
        return op[cle] or ""
    except (KeyError, IndexError):
        return ""


def extension_acceptee(chemin) -> bool:
    return Path(chemin).suffix.lower() in EXTENSIONS


def empreinte(chemin) -> str:
    """Empreinte SHA-256 du contenu : sert à reconnaître un fichier déjà joint."""
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def nom_sur(nom: str) -> str:
    """Nom de fichier sans chemin ni caractère interdit sous Windows."""
    nom = Path(str(nom).replace("\\", "/")).name
    nom = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", nom).strip(" .")
    return nom or "facture"


def lire_nom_facture(nom: str):
    """(date « AAAA-MM-JJ », montant) lus dans le nom du fichier, ou None.

    Le montant est positif : une facture est une dépense, c'est le signe de
    l'opération qui dit le sens."""
    m = _NOM.search(str(nom))
    if not m:
        return None
    # Toujours rendue avec des tirets, quel que soit le séparateur du nom.
    jour = f"{m['an']}-{m['mois']}-{m['jour']}"
    try:
        datetime.strptime(jour, "%Y-%m-%d")
    except ValueError:
        return None
    return jour, round(float(m["montant"].replace(",", ".")), 2)


def _jour(iso: str) -> date:
    return datetime.strptime(iso[:10], "%Y-%m-%d").date()


def suggerer(date_facture: str, montant: float, operations, deja) -> list:
    """Opérations qui peuvent correspondre à une facture, de la plus proche
    (en jours) à la plus lointaine.

    `operations` : dicts ou lignes avec « id », « date », « montant ».
    `deja` : identifiants des opérations qui ont déjà une facture.
    Une opération convient si c'est une dépense du même montant (au centime),
    datée dans la fenêtre autour de la facture."""
    try:
        d0 = _jour(date_facture)
    except ValueError:
        return []
    trouvees = []
    for op in operations:
        if op["id"] in deja:
            continue
        if round(-float(op["montant"]), 2) != round(float(montant), 2):
            continue                      # autre montant, ou crédit
        try:
            ecart = (_jour(op["date"]) - d0).days
        except ValueError:
            continue
        if -JOURS_AVANT <= ecart <= JOURS_APRES:
            trouvees.append((abs(ecart), op["date"], op))
    trouvees.sort(key=lambda t: (t[0], t[1]))
    return [t[2] for t in trouvees]


# ── Paiement en plusieurs fois (ex. Amazon « 4 fois ») ──────────────
# La facture porte le prix total ; la banque montre 3 ou 4 débits égaux,
# environ un mois d'écart, le premier le jour de l'achat. Les échéances
# peuvent dépasser un peu le total : ce sont les frais du paiement fractionné.
NOMBRES_ECHEANCES = (4, 3)
FRAIS_MAX = 0.035            # 3,5 % du prix au plus, au-delà ce n'est pas ça
PREMIERE_AVANT, PREMIERE_APRES = 3, 7       # jours autour de la facture
ECART_MIN, ECART_MAX = 20, 40               # jours entre deux échéances

# Plusieurs factures du même jour payées par un seul débit (Amazon groupe
# parfois deux commandes) : on essaie les combinaisons de 2 à 4 factures.
GROUPE_MAX = 4


def _centimes(x) -> int:
    return int(round(float(x) * 100))


def _debit(op) -> int:
    """Montant d'une dépense en centimes positifs (0 pour un crédit)."""
    c = -_centimes(op["montant"])
    return c if c > 0 else 0


def _ecart(op, date_facture: str):
    try:
        return (_jour(op["date"]) - _jour(date_facture)).days
    except ValueError:
        return None


def chercher_echeances(date_facture: str, montant: float, operations,
                       exclues) -> dict | None:
    """Série d'échéances qui paie la facture en 3 ou 4 fois, ou None.

    Toutes les échéances ont le même montant, au centime ; la première tombe
    autour de la date de la facture, les suivantes à 20 à 40 jours l'une de
    l'autre. Une série incomplète ne compte pas : mieux vaut ne rien proposer
    que se tromper."""
    total = _centimes(montant)
    libres = [op for op in operations if op["id"] not in exclues
              and _debit(op) and _ecart(op, date_facture) is not None]
    meilleure = None
    for k in NOMBRES_ECHEANCES:
        for premiere in libres:
            e0 = _ecart(premiere, date_facture)
            a = _debit(premiere)
            if not (-PREMIERE_AVANT <= e0 <= PREMIERE_APRES):
                continue
            if not (total <= k * a <= total * (1 + FRAIS_MAX) + 1):
                continue
            serie = [premiere]
            while len(serie) < k:
                d = _jour(serie[-1]["date"])
                suivantes = [op for op in libres if op not in serie
                             and _debit(op) == a
                             and ECART_MIN <= (_jour(op["date"]) - d).days
                             <= ECART_MAX]
                if not suivantes:
                    break
                # la plus proche d'« un mois plus tard »
                serie.append(min(suivantes, key=lambda op: abs(
                    (_jour(op["date"]) - d).days - 30)))
            if len(serie) == k and (meilleure is None
                                    or abs(e0) < meilleure[0]):
                meilleure = (abs(e0), {
                    "genre": "plusieurs fois", "operations": serie,
                    "frais": round((k * a - total) / 100, 2)})
        if meilleure:
            return meilleure[1]
    return None


def rapprocher_dossier(dossier, operations, deja, jointes=None) -> list[dict]:
    """Propose, pour chaque facture d'un dossier, de quoi la relier.

    Rend une liste, triée par date de facture, de
    {"fichier": Path, "date", "montant", "propositions": [...]}. Chaque
    proposition est {"genre", "operations": [...]} :
    - « exact » : une opération du même montant (une seule opération) ;
    - « plusieurs fois » : les 3 ou 4 échéances (avec « frais ») ;
    - « groupé » : un débit qui paie aussi d'autres factures du même jour
      (leurs noms dans « avec »).
    Une seule proposition : l'utilisateur n'a qu'à cocher. Plusieurs : il
    choisit. Aucune : à joindre à la main. Une opération n'est proposée qu'à
    une facture, sauf l'achat groupé, qui la partage par nature.

    `jointes` : {empreinte d'un fichier : ids des opérations où il est déjà
    joint}. Une facture du dossier déjà jointe (même contenu) est reconnue :
    ses opérations restent proposées pour ELLE (« deja_jointe »), et
    « complete » dit qu'il n'y a plus rien à ajouter. Ainsi un 4 fois joint
    à la main à sa première échéance se complète au lieu de disparaître."""
    lus = []
    for f in sorted(Path(dossier).iterdir()):
        if f.is_file() and extension_acceptee(f):
            lus.append((f, lire_nom_facture(f.name)))
    lus.sort(key=lambda t: (t[1][0] if t[1] else "9999", t[0].name))
    props = {f: [] for f, _ in lus}
    lisibles = [(f, lu) for f, lu in lus if lu]
    deja_f = {}
    for f, _ in lus:
        try:
            deja_f[f] = set((jointes or {}).get(empreinte(f), set()))
        except OSError:
            deja_f[f] = set()
    # Les opérations des factures du dossier redeviennent disponibles : elles
    # leur reviendront (même montant, même date), et un 4 fois commencé se
    # retrouve en entier.
    prises = set(deja) - set().union(*deja_f.values())

    # 1. Montant exact. Les factures qui n'ont qu'un candidat le prennent,
    #    la plus proche en date d'abord : deux factures de même montant ne
    #    se disputent plus la ligne au bénéfice de la première venue.
    # Opérations possibles pour chaque facture : celles du magasin, s'il est
    # lu dans le nom du fichier ; sinon toutes, comme avant.
    magasins = {f: lire_magasin(f.name) for f, _ in lisibles}
    ops_de = {f: [op for op in operations
                  if libelle_du_magasin(op, magasins[f])]
              for f, _ in lisibles}
    cands = {f: suggerer(lu[0], lu[1], ops_de[f], prises)
             for f, lu in lisibles}
    seules = sorted(((abs(_ecart(c[0], lu[0])), f) for f, lu in lisibles
                     if len(c := cands[f]) == 1), key=lambda t: t[0])
    for _, f in seules:
        op = cands[f][0]
        if op["id"] not in prises:
            prises.add(op["id"])
            props[f] = [{"genre": "exact", "operations": [op]}]
    for f, lu in lisibles:
        if len(cands[f]) > 1:
            libres = [op for op in cands[f] if op["id"] not in prises]
            if len(libres) == 1:
                prises.add(libres[0]["id"])
            # Plusieurs : montrées toutes, aucune réservée pour une autre
            # facture, et pas réutilisées plus bas (l'utilisateur tranche).
            prises.update(op["id"] for op in libres)
            props[f] = [{"genre": "exact", "operations": [op]}
                        for op in libres]

    # 2. Plusieurs factures du même jour payées par un seul débit.
    from itertools import combinations
    restantes = [(f, lu) for f, lu in lisibles if not props[f]]
    par_jour = {}
    for f, lu in restantes:
        par_jour.setdefault(lu[0], []).append((f, lu))
    for jour, groupe in par_jour.items():
        for taille in range(min(len(groupe), GROUPE_MAX), 1, -1):
            for combo in combinations(groupe, taille):
                if any(props[f] for f, _ in combo):
                    continue
                somme = sum(_centimes(lu[1]) for _, lu in combo)
                # Le débit doit porter le magasin de CHACUNE des factures.
                debits = [op for op in operations if op["id"] not in prises
                          and all(libelle_du_magasin(op, magasins[g])
                                  for g, _ in combo)
                          and _debit(op) == somme
                          and (e := _ecart(op, jour)) is not None
                          and -JOURS_AVANT <= e <= JOURS_APRES]
                if not debits:
                    continue
                op = min(debits, key=lambda o: abs(_ecart(o, jour)))
                prises.add(op["id"])
                for f, _ in combo:
                    props[f] = [{"genre": "groupé", "operations": [op],
                                 "avec": [g.name for g, _ in combo
                                          if g != f]}]

    # 3. Paiement en plusieurs fois.
    for f, lu in lisibles:
        if props[f]:
            continue
        serie = chercher_echeances(lu[0], lu[1], ops_de[f], prises)
        if serie:
            prises.update(op["id"] for op in serie["operations"])
            props[f] = [serie]

    def complete(f):
        """Déjà jointe et rien à ajouter : aucune proposition, ou une seule
        dont toutes les opérations l'ont déjà."""
        if not deja_f[f]:
            return False
        p = props[f]
        return not p or (len(p) == 1 and {op["id"] for op in p[0][
            "operations"]} <= deja_f[f])

    return [{"fichier": f, "date": lu[0] if lu else None,
             "montant": lu[1] if lu else None, "propositions": props[f],
             "deja_jointe": deja_f[f], "complete": complete(f)}
            for f, lu in lus]
