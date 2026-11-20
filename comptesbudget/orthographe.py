"""Correcteur d'orthographe français pour les zones de texte libre (la Note).

Le correcteur est FACULTATIF. Il s'appuie sur le module pyspellchecker
(licence MIT, dictionnaire français intégré), qui exige Python 3.10 alors
que Pécule promet de marcher dès Python 3.9. Sans ce module, le correcteur
ne signale rien, ne propose rien et ne lève aucune erreur : la case Note
fonctionne comme avant (décision de l'auteur du 05-11-2026, option A).

Ce que le correcteur ne vérifie jamais, pour ne pas souligner à tort :
- les mots de moins de trois lettres ;
- les mots qui contiennent un chiffre (« 12h30 », « 2ème ») ;
- les sigles tout en majuscules (« EDF ») ;
- les mots avec une majuscule au milieu, souvent des marques (« iPhone ») ;
- les mots de l'utilisateur : son dictionnaire personnel, les mots ignorés
  pendant la séance, et les mots déjà présents dans ses libellés et
  catégories (noms de magasins, de villes...).

Le dictionnaire personnel est un simple fichier texte (un mot par ligne,
en UTF-8), rangé à côté de la base : la base elle-même n'est pas modifiée.

Sans Qt, pour se tester sans fenêtre. Toutes les fonctions sont pensées
pour Python 3.9 (pas de notation « X | Y »).
"""

import os
import re
import tempfile
from typing import Iterable, List, Optional, Set, Tuple

# Nom du fichier du dictionnaire personnel, à placer à côté de comptes.db.
NOM_FICHIER_MOTS_PERSO = "mots-perso.txt"

# Première ligne du fichier, pour qui l'ouvrirait dans le Bloc-notes.
_ENTETE = "# Mots ajoutés au dictionnaire de Pécule (un par ligne)"

# Un « mot » : des lettres ou des chiffres, avec des traits d'union
# intérieurs (« trop-perçu »). L'apostrophe, droite ou typographique,
# n'en fait pas partie : « l'échéance » donne « l » puis « échéance ».
_MOT = re.compile(r"\w+(?:-\w+)*")

# Au-delà de cette longueur, chercher des suggestions devient lent
# (des milliers de combinaisons) : on n'en propose pas.
_LONGUEUR_MAX_SUGGESTION = 20

# Le dictionnaire, chargé une seule fois pour toute la séance.
# None : pas encore chargé ; False : module absent ou dictionnaire abîmé.
_dictionnaire_cache = None


def _charger_dictionnaire():
    """Le dictionnaire français de pyspellchecker, ou None s'il manque.

    Toute erreur (module absent, Python trop ancien, fichier du dictionnaire
    abîmé) donne None : le correcteur se tait au lieu d'empêcher la saisie.
    """
    global _dictionnaire_cache
    if _dictionnaire_cache is None:
        try:
            from spellchecker import SpellChecker
            _dictionnaire_cache = SpellChecker(language="fr")
        except Exception:
            _dictionnaire_cache = False
    return _dictionnaire_cache or None


def disponible() -> bool:
    """Le correcteur peut-il fonctionner sur ce poste ?"""
    return _charger_dictionnaire() is not None


def _normaliser(mot: str) -> str:
    """La forme sous laquelle on cherche un mot dans les dictionnaires.

    En minuscules, et avec « œ » et « æ » écrits en deux lettres : le
    dictionnaire connaît « soeur » mais pas « sœur » (essai du 05-11-2026).
    L'apostrophe typographique est ramenée à l'apostrophe droite.
    """
    mot = mot.lower().replace("’", "'")
    return mot.replace("œ", "oe").replace("æ", "ae")


def _a_ne_pas_verifier(mot: str) -> bool:
    """Vrai pour les mots qu'on ne vérifie jamais (voir l'en-tête)."""
    if len(mot) < 3:
        return True
    if any(c.isdigit() or c == "_" for c in mot):
        return True
    if mot.isupper():
        return True       # sigle : EDF, SNCF
    if any(c.isupper() for c in mot[1:]):
        return True       # majuscule au milieu : iPhone, McDo
    return False


def _avec_la_casse_de(modele: str, mot: str) -> str:
    """Rend `mot` avec une majuscule initiale si `modele` en avait une."""
    if modele[:1].isupper():
        return mot[:1].upper() + mot[1:]
    return mot


class Correcteur:
    """Le correcteur d'une séance : dictionnaire français + mots de l'utilisateur.

    `chemin_mots_perso` : le fichier du dictionnaire personnel (il peut ne
    pas encore exister ; il sera créé au premier mot ajouté).
    """

    def __init__(self, chemin_mots_perso: str):
        self._dico = _charger_dictionnaire()
        self._chemin = chemin_mots_perso
        self._mots_perso: Set[str] = set()   # retenus dans le fichier
        self._mots_ignores: Set[str] = set()  # pour la séance seulement
        self._mots_connus: Set[str] = set()   # tirés des libellés, catégories
        # Si le fichier existe mais n'a pas pu être lu, on ne l'écrasera
        # jamais : on perdrait les mots que l'utilisateur y avait mis.
        self._fichier_illisible = False
        self._lire_mots_perso()

    @property
    def est_disponible(self) -> bool:
        return self._dico is not None

    # --- Dictionnaire personnel ----------------------------------------------

    def _lire_mots_perso(self) -> None:
        try:
            with open(self._chemin, encoding="utf-8-sig", errors="replace") as f:
                for ligne in f:
                    ligne = ligne.strip()
                    if ligne and not ligne.startswith("#"):
                        self._mots_perso.add(_normaliser(ligne))
        except FileNotFoundError:
            pass                      # pas encore de mot ajouté : normal
        except OSError:
            self._fichier_illisible = True

    def _ecrire_mots_perso(self) -> None:
        """Réécrit le fichier en entier, sans risque de le laisser à moitié.

        On écrit d'abord un fichier temporaire dans le même dossier, puis on
        le met à la place de l'ancien d'un seul coup (os.replace) : une
        coupure de courant laisse l'ancien fichier ou le nouveau, jamais un
        fichier tronqué.
        """
        if self._fichier_illisible:
            raise OSError(f"Le fichier {self._chemin} n'a pas pu être lu : "
                          "il n'est pas remplacé, pour ne pas perdre ses mots.")
        dossier = os.path.dirname(os.path.abspath(self._chemin))
        descripteur, temporaire = tempfile.mkstemp(
            prefix=".mots-perso-", suffix=".tmp", dir=dossier)
        try:
            with os.fdopen(descripteur, "w", encoding="utf-8", newline="\n") as f:
                f.write(_ENTETE + "\n")
                for mot in sorted(self._mots_perso):
                    f.write(mot + "\n")
            os.replace(temporaire, self._chemin)
        except BaseException:
            try:
                os.remove(temporaire)
            except OSError:
                pass
            raise

    def ajouter_au_dictionnaire(self, mot: str) -> None:
        """Retient `mot` pour toujours (écrit dans le fichier personnel).

        Le mot est accepté tout de suite pour la séance, même si l'écriture
        du fichier échoue ; l'erreur (OSError) remonte alors pour être dite.
        """
        forme = _normaliser(mot.strip())
        if not forme:
            return
        self._mots_ignores.add(forme)
        if forme in self._mots_perso:
            return
        self._mots_perso.add(forme)
        self._ecrire_mots_perso()

    def ignorer(self, mot: str) -> None:
        """Accepte `mot` jusqu'à la fermeture de Pécule, sans rien écrire."""
        self._mots_ignores.add(_normaliser(mot.strip()))

    def ajouter_mots_connus(self, textes: Iterable[str]) -> None:
        """Accepte tous les mots présents dans `textes` (libellés, catégories)."""
        for texte in textes:
            for m in _MOT.finditer(texte or ""):
                forme = _normaliser(m.group())
                self._mots_connus.add(forme)
                # Un mot composé connu rend aussi connues ses parties.
                self._mots_connus.update(forme.split("-"))

    # --- Vérification ----------------------------------------------------------

    def _est_accepte(self, forme: str) -> bool:
        """`forme` (déjà normalisée) est-elle un mot connu ?"""
        if (forme in self._mots_perso or forme in self._mots_ignores
                or forme in self._mots_connus):
            return True
        return bool(self._dico.known([forme]))

    def _mot_juste(self, mot: str) -> bool:
        forme = _normaliser(mot)
        if self._est_accepte(forme):
            return True
        # Mot composé absent du dictionnaire : juste si chacune de ses
        # parties l'est (« trop-perçu » ; « à » dans « c'est-à-dire »).
        if "-" in forme:
            return all(len(p) < 3 or self._est_accepte(p)
                       for p in forme.split("-"))
        return False

    def fautes(self, texte: str) -> List[Tuple[int, int]]:
        """Les mots inconnus de `texte`, en (position, longueur), dans l'ordre.

        Sert à souligner les fautes : la position est celle du premier
        caractère du mot dans `texte`. Sans dictionnaire : liste vide.
        """
        if self._dico is None or not texte:
            return []
        resultat = []
        for m in _MOT.finditer(texte):
            mot = m.group()
            if _a_ne_pas_verifier(mot) or self._mot_juste(mot):
                continue
            resultat.append((m.start(), len(mot)))
        return resultat

    def suggestions(self, mot: str, nombre: int = 5) -> List[str]:
        """Au plus `nombre` corrections pour `mot`, les plus courantes d'abord.

        Elles gardent la majuscule initiale du mot tapé. Liste vide si le
        correcteur n'est pas disponible ou s'il ne trouve rien d'approchant.
        """
        if self._dico is None or not mot or len(mot) > _LONGUEUR_MAX_SUGGESTION:
            return []
        forme = _normaliser(mot)
        candidats: Optional[Set[str]] = self._dico.candidates(forme)
        if not candidats:
            return []
        candidats = {c for c in candidats if c != forme and self._dico.known([c])}
        # Les plus fréquents d'abord ; à fréquence égale, l'ordre alphabétique,
        # pour que la liste soit toujours la même.
        ordre = sorted(candidats,
                       key=lambda c: (-self._dico.word_usage_frequency(c), c))
        return [_avec_la_casse_de(mot, c) for c in ordre[:nombre]]
