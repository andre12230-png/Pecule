"""Cohérence des métadonnées publiques de distribution de la version courante."""

import json
from pathlib import Path
import re


def test_manifestes_winget_correspondent_a_scoop():
    """Scoop et Winget doivent proposer la même archive et son empreinte."""
    racine = Path(__file__).resolve().parents[1]
    scoop = json.loads((racine / "bucket" / "pecule.json").read_text(encoding="utf-8"))
    version = scoop["version"]
    archive = scoop["architecture"]["64bit"]
    dossier = racine / "winget" / "manifests" / "a" / "andre12230-png" / "Pecule" / version
    manifestes = sorted(dossier.glob("*.yaml"))
    assert len(manifestes) == 4, "Les quatre manifestes Winget sont attendus."

    def champ(texte, nom):
        # Ces champs sont des scalaires YAML simples, sans bloc ni liste.
        valeurs = re.findall(rf"^\s*{re.escape(nom)}:\s*([^\r\n]+?)\s*$", texte, re.MULTILINE)
        assert len(valeurs) == 1, f"Champ {nom} absent ou répété."
        return valeurs[0].strip("\"'")

    types = []
    for manifeste in manifestes:
        texte = manifeste.read_text(encoding="utf-8")
        assert champ(texte, "PackageVersion") == version
        type_manifeste = champ(texte, "ManifestType")
        types.append(type_manifeste)
        if type_manifeste == "installer":
            assert champ(texte, "InstallerUrl") == archive["url"]
            assert champ(texte, "InstallerSha256").lower() == archive["hash"].lower()
    assert sorted(types) == ["defaultLocale", "installer", "locale", "version"]


def test_scoop_conserve_les_factures_jointes(tmp_path):
    """Une mise à jour par Scoop remplace le dossier du programme et ne garde
    que ce que cite `persist`. Le dossier des factures jointes doit y figurer,
    sinon elles restent dans l'ancienne version et deviennent introuvables
    (relecture du 29-12-2026)."""
    from comptesbudget.database import Database

    racine = Path(__file__).resolve().parents[1]
    scoop = json.loads((racine / "bucket" / "pecule.json").read_text(encoding="utf-8"))
    db = Database(str(tmp_path / "comptes.db"))
    try:
        # Le nom est lu dans le code : s'il change un jour, ce test le dira.
        dossier = db.dossier_pieces().name
    finally:
        db.conn.close()
    assert dossier in scoop["persist"]
    assert {"comptes.db", "sauvegardes"} <= set(scoop["persist"])
