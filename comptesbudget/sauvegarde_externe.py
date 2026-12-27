"""Sauvegarde des données sur un support externe (clé USB, disque).

Les sauvegardes automatiques (sauvegardes/) restent sur le même disque que la
base : si ce disque lâche, ou si le PC est volé, tout part ensemble. Ce
module copie la base vers un dossier choisi par l'utilisateur, dans un
sous-dossier daté, puis VÉRIFIE chaque copie octet pour octet avant
d'annoncer que c'est fait.

Même module que dans Gestion Photovoltaïque (15/09/2026), plus
instantane_sqlite() : une base ouverte ne se copie pas comme un fichier
ordinaire, voir cette fonction. Il ne dépend pas de l'interface et
n'effectue aucun accès réseau.
"""
from __future__ import annotations

import errno
import hashlib
import os
import shutil
import sqlite3
import stat
import time
from datetime import date, datetime
from pathlib import Path

from .erreurs import erreur_en_clair


class SauvegardeImpossible(Exception):
    """Échec expliqué en français, à montrer tel quel à l'utilisateur."""


def _empreinte(chemin: Path) -> str:
    return hashlib.sha256(chemin.read_bytes()).hexdigest()


def instantane_sqlite(connexion: sqlite3.Connection, cible: Path) -> Path:
    """Copie cohérente d'une base SQLite ouverte, dans le fichier `cible`.

    Copier comptes.db comme un fichier ordinaire pendant que Pécule s'en
    sert pourrait saisir une écriture à moitié faite. L'API de sauvegarde de
    SQLite, elle, produit toujours une base complète et cohérente. On
    vérifie ensuite son intégrité : une copie abîmée ne doit jamais partir
    sur la clé.
    """
    cible = Path(cible)
    if cible.exists():
        cible.unlink()
    dest = sqlite3.connect(cible)
    try:
        connexion.backup(dest)
        verdict = dest.execute("PRAGMA integrity_check").fetchone()[0]
    finally:
        dest.close()
    if verdict != "ok":
        raise SauvegardeImpossible(
            "La base de données n'a pas pu être copiée proprement "
            f"({verdict}). Rien n'a été écrit sur la clé.")
    return cible


def texte_lisezmoi(nom_appli: str, version: str, quand: datetime,
                   fichiers: list[str], dossier_donnees: Path,
                   dossiers: list[str] | None = None) -> str:
    """Le mode d'emploi déposé à côté des copies : sans lui, une sauvegarde
    retrouvée dans deux ans sur une clé ne dit pas quoi en faire."""
    liste = "\n".join(f"  - {nom}" for nom in fichiers)
    # Dossiers entiers (ex. « pieces » : les factures jointes), recopiés avec
    # tout leur contenu.
    liste += "".join(f"\n  - {nom}  (dossier entier)" for nom in dossiers or [])
    return (
        f"Sauvegarde faite par {nom_appli} {version}\n"
        f"le {quand:%d/%m/%Y à %H:%M}.\n"
        "\n"
        "Fichiers sauvegardés :\n"
        f"{liste}\n"
        "\n"
        "POUR LA REMETTRE EN SERVICE\n"
        "\n"
        f"1. Fermez {nom_appli}.\n"
        "2. Ouvrez le dossier de vos données. Sur l'ordinateur où cette\n"
        "   sauvegarde a été faite, c'était :\n"
        f"   {dossier_donnees}\n"
        "3. Recopiez-y les fichiers ci-dessus, en acceptant de remplacer\n"
        "   ceux qui s'y trouvent.\n"
        f"4. Relancez {nom_appli}.\n"
    )


# Suffixe du dossier tant que la copie n'est pas finie ET vérifiée.
EN_COURS = " (incomplète)"


def _echec_de_copie(e: OSError) -> "SauvegardeImpossible":
    """L'erreur à annoncer quand la copie s'est arrêtée en route."""
    if e.errno == errno.ENOSPC or getattr(e, "winerror", None) in (39, 112):
        return SauvegardeImpossible(
            "La copie a échoué : la clé (ou le disque) est pleine. Libérez de "
            "la place, ou choisissez un autre support, puis réessayez.")
    return SauvegardeImpossible(
        f"La copie a échoué. {_raison(e)}\n\nLa clé est-elle pleine, "
        "retirée ou protégée en écriture ?")


def _raison(e: OSError) -> str:
    """La raison d'un échec de copie, en français. Pour un dossier entier,
    Python réunit ses erreurs dans une liste de (source, copie, texte
    anglais) : elle ne se montre pas."""
    if isinstance(e, shutil.Error):
        return "Tous les fichiers n'ont pas pu être copiés."
    return erreur_en_clair(e)


def _effacer(dossier: Path) -> None:
    """Efface la copie ratée que `sauvegarder` vient de créer, si la clé le
    permet encore. Ne lève jamais : l'échec à annoncer est celui de la copie."""
    # Les copies gardent l'attribut « lecture seule » de l'original, et
    # Windows refuse d'effacer un tel fichier : on le lève d'abord.
    try:
        for f in dossier.rglob("*"):
            if f.is_file():
                os.chmod(f, stat.S_IREAD | stat.S_IWRITE)
    except OSError:
        pass
    shutil.rmtree(dossier, ignore_errors=True)


def _donner_son_nom(en_cours: Path, cible: Path) -> None:
    """Donne à la sauvegarde vérifiée son nom définitif. Un antivirus qui
    lit les copies peut retenir le dossier un instant : on insiste un peu."""
    for essai in range(10):
        try:
            en_cours.rename(cible)
            return
        except OSError as e:
            if essai == 9:
                raise SauvegardeImpossible(
                    "La copie n'a pas pu être terminée. "
                    f"{_raison(e)} Réessayez.") from e
            time.sleep(0.3)


def _copier_et_verifier(presents: list[Path], a_copier: list[Path],
                        dossier: Path, lisezmoi: str) -> None:
    """Copie tout dans `dossier`, puis compare chaque copie à l'original."""
    try:
        for f in presents:
            shutil.copy2(f, dossier / f.name)
        for d in a_copier:
            shutil.copytree(d, dossier / d.name)
        (dossier / "LISEZMOI.txt").write_text(lisezmoi, encoding="utf-8")
    except OSError as e:
        raise _echec_de_copie(e) from e

    # Une copie n'est une sauvegarde que si elle est identique à l'original.
    for f in presents:
        try:
            identique = _empreinte(f) == _empreinte(dossier / f.name)
        except OSError as e:
            raise SauvegardeImpossible(
                f"La copie de {f.name} n'a pas pu être vérifiée. "
                f"{_raison(e)} La clé a-t-elle été retirée ? Ne "
                "comptez pas sur cette sauvegarde, et réessayez.") from e
        if not identique:
            raise SauvegardeImpossible(
                f"La copie de {f.name} ne correspond pas à l'original : ne "
                "comptez pas sur cette sauvegarde, et réessayez sur un autre "
                "support.")
    for d in a_copier:
        for f in (x for x in d.rglob("*") if x.is_file()):
            copie = dossier / d.name / f.relative_to(d)
            try:
                identique = _empreinte(f) == _empreinte(copie)
            except OSError as e:
                raise SauvegardeImpossible(
                    f"La copie de {f.name} n'a pas pu être vérifiée. "
                    f"{_raison(e)} Ne comptez pas sur cette "
                    "sauvegarde, et réessayez.") from e
            if not identique:
                raise SauvegardeImpossible(
                    f"La copie de {f.name} ne correspond pas à l'original : "
                    "ne comptez pas sur cette sauvegarde, et réessayez sur un "
                    "autre support.")


def sauvegarder(fichiers: list[Path | None], destination: Path,
                dossier_donnees: Path, nom_appli: str, version: str,
                maintenant: datetime | None = None,
                dossiers: list[Path | None] | None = None
                ) -> tuple[Path, list[str]]:
    """Copie les fichiers existants dans un sous-dossier daté de
    `destination`, et vérifie chaque copie.

    Renvoie le dossier créé et la liste des fichiers copiés. Lève
    SauvegardeImpossible, avec un message compréhensible, si la sauvegarde
    ne peut pas être faite ou ne peut pas être garantie.

    `dossiers` (facultatif) : dossiers recopiés en entier, dans le même
    sous-dossier daté, avec la même vérification fichier par fichier. Un
    dossier absent ou vide est ignoré.

    Tant que tout n'est pas copié et vérifié, le dossier porte la mention
    « (incomplète) » ; en cas d'échec, il est effacé. Une clé pleine laissait
    sinon un dossier qui ressemblait à une bonne sauvegarde (27-12-2026).
    """
    quand = maintenant or datetime.now()
    destination = Path(destination)
    if not destination.is_dir():
        raise SauvegardeImpossible(
            "Le dossier choisi est introuvable. La clé USB a-t-elle été "
            "retirée ?")
    # Sauvegarder dans le dossier des données lui-même ne protège de rien.
    if destination.resolve().is_relative_to(Path(dossier_donnees).resolve()):
        raise SauvegardeImpossible(
            "Ce dossier est celui de vos données : une copie à cet endroit "
            "disparaîtrait avec elles. Choisissez une clé USB ou un disque "
            "externe.")

    presents = [Path(f) for f in fichiers if f and Path(f).is_file()]
    if not presents:
        raise SauvegardeImpossible(
            "Il n'y a encore aucune donnée à sauvegarder.")

    base = f"Sauvegarde {nom_appli} {quand:%Y-%m-%d %Hh%M}"
    cible = destination / base
    n = 2
    # Deux sauvegardes dans la même minute, ou un reste jamais effacé.
    while cible.exists() or cible.with_name(cible.name + EN_COURS).exists():
        cible = destination / f"{base} ({n})"
        n += 1
    en_cours = cible.with_name(cible.name + EN_COURS)

    noms = [f.name for f in presents]
    # Dossiers à recopier : seulement ceux qui existent et contiennent des fichiers.
    a_copier = [Path(d) for d in (dossiers or [])
                if d and Path(d).is_dir()
                and any(x.is_file() for x in Path(d).rglob("*"))]
    # Créé à part : en cas d'échec, on n'efface que le dossier qu'on vient
    # soi-même de créer.
    try:
        en_cours.mkdir()
    except OSError as e:
        raise _echec_de_copie(e) from e
    try:
        _copier_et_verifier(presents, a_copier, en_cours, texte_lisezmoi(
            nom_appli, version, quand, noms, dossier_donnees,
            [d.name for d in a_copier]))
        _donner_son_nom(en_cours, cible)
    except BaseException as e:
        _effacer(en_cours)
        # Clé retirée ou bloquée : rien n'a pu être effacé, ou on ne peut
        # plus le savoir. Le dire, pour que ce reste ne trompe personne.
        if (isinstance(e, SauvegardeImpossible)
                and (en_cours.exists() or not destination.is_dir())):
            raise SauvegardeImpossible(
                f"{e}\n\nSi un dossier « {en_cours.name} » est resté sur "
                "la clé, supprimez-le : ce n'est pas une sauvegarde.") from e
        raise
    return cible, noms


# ---------- rappel de sauvegarde externe (28/09/2026) ----------
# Commun aux trois applications. Chacune retient la date de sa derniere
# sauvegarde externe reussie (dans ses propres reglages) et montre ce rappel
# sur sa page d'accueil. Le texte est le meme partout.

SEUIL_RAPPEL_JOURS = 30


def rappel_sauvegarde_externe(derniere: str | None, depuis: str | None,
                              aujourd_hui: date | None = None,
                              seuil_jours: int = SEUIL_RAPPEL_JOURS
                              ) -> str | None:
    """Une phrase a afficher quand la derniere sauvegarde externe date de
    `seuil_jours` ou plus, ou None s'il n'y a rien a dire.

    `derniere` : date (AAAA-MM-JJ) de la derniere sauvegarde externe
    reussie, None s'il n'y en a jamais eu. `depuis` : date a partir de
    laquelle compter quand il n'y en a jamais eu (premiere utilisation de
    l'application) ; sans elle, on se tait plutot que de relancer un
    utilisateur qui vient d'installer l'application."""
    aujourd_hui = aujourd_hui or date.today()
    if derniere:
        try:
            jours = (aujourd_hui - date.fromisoformat(derniere[:10])).days
        except ValueError:
            return None
        if jours < seuil_jours:
            return None
        return (f"Aucune sauvegarde externe depuis {jours} jours : le bouton "
                "« Sauvegarde externe » (dans « Mes données… ») copie vos données sur une clé USB "
                "ou un disque, à l'abri d'une panne de cet ordinateur.")
    if not depuis:
        return None
    try:
        jours = (aujourd_hui - date.fromisoformat(depuis[:10])).days
    except ValueError:
        return None
    if jours < seuil_jours:
        return None
    return ("Vos données n'ont encore jamais été copiées hors de cet "
            "ordinateur : « Sauvegarde externe » (dans « Mes données… ») les met sur une "
            "clé USB ou un disque, à l'abri d'une panne.")
