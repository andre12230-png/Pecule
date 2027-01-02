# Pécule — notes pour les développeurs

Ce fichier s'adresse à qui veut lancer Pécule depuis son code, construire
l'exécutable ou comprendre comment le projet est organisé. Pour utiliser
Pécule, le [README](README.md) suffit.

Le code est écrit par Claude Code, l'assistant de programmation d'Anthropic,
sous la direction de l'auteur (voir « Comment Pécule est fait » dans le
[README](README.md#comment-pécule-est-fait)).

---

## Installation et lancement

**Prérequis :** Python ≥ 3.9 (les annotations `list[...]` l'exigent ; développé
et testé avec 3.13 / 3.14) et la dépendance **PySide6**.

```bash
pip install PySide6
```

**Lancer l'application.** Sous Windows, utilisez `py`, le Python Launcher
officiel : quand plusieurs
Python sont installés, `python` désigne celui du PATH, qui n'est pas forcément
celui où PySide6 a été installé.

```bash
py pecule.py
```

On peut aussi double-cliquer sur [`Lancer-Pecule.bat`](Lancer-Pecule.bat) : il
utilise `pyw`, la variante du lanceur qui n'ouvre pas de console noire derrière
l'application (et retombe sur `py` si `pyw` est absent). Ou lancer le paquet
directement :

```bash
py -m comptesbudget
```

---

## Construction d'un exécutable autonome

Le script [`Construire-Exe.bat`](Construire-Exe.bat) produit, via **PyInstaller**,
un **dossier autonome** `dist\Pecule\` : `Pecule.exe` et ses bibliothèques
dans `_internal\`, soit environ 130 Mo — une cinquantaine une fois compressé.
C'est ce dossier qui est publié en `.zip`, et une mise à jour ne remplace que ces
deux éléments : ni `comptes.db` ni `sauvegardes\` ne sont touchés.

```bash
py outils\version_exe.py build\version-exe.txt
py -m PyInstaller --noconfirm --onedir --windowed ^
    --name "Pecule" --icon Budget.ico ^
    --version-file build\version-exe.txt --add-data "Budget.ico;." ^
    --distpath dist --workpath build --specpath build pecule.py
```

Le premier appel écrit les **informations d'identité** du `.exe` (nom, version,
copyright) à partir de `APP_VERSION` : sans elles, l'avertissement SmartScreen de
Windows affiche « Éditeur inconnu » et un panneau vide. Le script passe ces
chemins en **absolu**, car `--add-data`, `--icon` et `--version-file` sont résolus
depuis le `--specpath` et non depuis le dossier courant.

Le point d'entrée reste `pecule.py` : PyInstaller suit l'import du package
et embarque automatiquement tout `comptesbudget/`.

---

## Architecture du projet

Le code est organisé en un **lanceur léger** (`pecule.py`) et un **package
`comptesbudget/`** découpé en couches. Les dépendances sont **strictement
descendantes (graphe acyclique)** : l'interface dépend de la logique, qui dépend
de la fondation — jamais l'inverse.

```mermaid
flowchart TD
    L["pecule.py — lanceur"] --> APP["comptesbudget/app.py — main()"]
    APP --> MW["ui/main_window.py — MainWindow"]
    MW --> V["ui/views/ — 8 vues"]
    MW --> C["ui/ — dialogs · assistants · models · widgets · report · search"]
    MW --> LOG["Logique métier (Python pur)"]
    MW --> F["Fondation"]
    V --> C
    V --> LOG
    C --> LOG
    LOG --> F
    C --> F
    V --> F

    subgraph LOG_G ["Logique métier — testable sans Qt"]
        LOG
        R["rules · labels · recurring · csv_import · ofx_import · qif_import · sync"]
    end
    subgraph F_G ["Fondation"]
        F
        FF["constants · utils · database · accords · erreurs · sauvegarde_externe · destinations"]
    end
```

### Arborescence

```
pecule.py            Lanceur (point d'entrée des .bat et de PyInstaller)
comptesbudget/
├── __init__.py
├── __main__.py              Permet « py -m comptesbudget »
├── app.py                   main() : QApplication, palette, lancement
├── theme.py                 Palettes clair et sombre (couleurs de l'interface)
├── premier_theme.py         Choix Clair / Sombre au tout premier lancement (Qt)
│
│   ── Fondation (Python pur, sans Qt) ──
├── constants.py             Catégories, couleurs, règles d'harmonisation,
│                            fréquences, chemins, numéro de version
├── utils.py                 Dates, formatage €, normalisation, sauvegarde
├── database.py              class Database (schéma + accès SQLite)
├── destinations.py          Où un export peut écrire : refuse les fichiers de comptes
│
│   ── Logique métier (Python pur, sans Qt) ──
├── rules.py                 Auto-catégorisation (matches_rule, apply_rules_to_tx)
├── labels.py                Nettoyage et profilage des libellés
├── recurring.py             Occurrences récurrentes + détection automatique
├── csv_import.py            Import des relevés bancaires CSV
├── ofx_import.py            Import des relevés bancaires OFX (compte et carte)
├── qif_import.py            Import des fichiers QIF (autres logiciels)
├── sync.py                  Moteur de fusion (LWW) : export et restauration
│                            de ⚙️ Paramètres › Avancé
├── export_csv.py            Export CSV des opérations affichées (pour Excel)
├── accords.py               Accorder un mot avec un nombre (« 1 jour », « 2 jours »)
├── erreurs.py               Erreurs techniques dites en français (module
│                            commun aux trois applications de l'auteur)
├── sauvegarde_externe.py    Copie vérifiée sur clé USB ou disque (commun)
│
└── ui/                      ── Interface (PySide6/Qt) ──
    ├── models.py            TxTableModel (modèle de table)
    ├── widgets.py           PeriodBar (sélecteur de période)
    ├── flow_layout.py       FlowLayout : barre d'outils qui passe à la ligne
    ├── dialogs.py           Édition : transaction, réglages, règle, récurrence
    ├── assistants.py        Harmonisation, pré-remplissage du prévisionnel
    ├── report.py            Rapport du mois (HTML)
    ├── impression.py        « Imprimer… » : aperçu commun, opérations, Bilan
    ├── search.py            Recherche globale (Ctrl+F)
    ├── recapitulatif.py     « Soldes des comptes » : soldes côte à côte et total
    ├── avis.py              « Votre avis » : le questionnaire, dans le navigateur
    ├── mise_a_jour.py       « Mise à jour » : la page de la dernière version
    ├── main_window.py       MainWindow : assemble onglets et menu d'actions
    └── views/
        ├── operations.py    Vue Opérations
        ├── bilan.py         Vue Bilan
        ├── budget.py        Vue Budget
        ├── categories.py    Vue Catégories
        ├── subcategories.py Vue Sous-catégories
        ├── previsionnel.py  Vue Prévisionnel
        ├── rules_view.py    Vue Règles auto
        └── notice.py        Vue Notice (ouverte en fenêtre, pas en onglet)

outils/
├── audit_recurrences.py    Confronte les récurrences déclarées aux opérations
│                           réellement passées en banque
├── captures_promo.py       Refabrique les captures de docs/media/ à partir
│                           d'une base de démonstration inventée
├── couverture.py           Refabrique les images de couverture de docs/media/
├── dessiner_icone.py       Dessine l'icône (Budget.ico) et le logo du site
├── fabriquer_github.py     Fabrique le programme sur les machines de GitHub
├── faire_archive.py        Fabrique le .zip de la release et son empreinte
├── faire_installeur.py     Fabrique l'installeur Pecule-Setup.exe
├── pecule.iss              Recette de l'installeur (Inno Setup 6)
├── version_exe.py          Écrit les informations de version de l'exécutable
├── versions-demarreur.txt    PyInstaller en code source, pour compiler son démarreur
└── versions-fabrication.txt  Versions exactes des outils, pour GitHub

.github/workflows/         Fabrication par GitHub, lancée à la main

tests/                     Suite pytest : couche métier et smoke tests de l'UI
docs/                      Site de présentation, publié par GitHub Pages
├── index.html             Accueil : téléchargement, captures, description
├── import-csv.html        Aide à l'import, plus une page par banque
├── import-csv-problemes.html
├── confidentialite.html
├── sitemap.xml
└── media/                 Logo et captures d'écran

bucket/pecule.json         Manifeste Scoop (version publiée + empreinte)
winget/                    Manifestes Winget — voir winget/README.md
JOURNAL.md                 Carnet de bord des séances de travail
```

Pour refaire les captures de la page de présentation après un changement
d'interface :

```bash
py outils/captures_promo.py
```

Le script fabrique une base de démonstration dans un dossier temporaire,
photographie les quatre onglets de la vitrine, puis efface cette base. Aucune
donnée réelle n'y figure, et votre `comptes.db` n'est jamais ouvert.

Pour préparer une release, après `Construire-Exe.bat` :

```bash
py outils/faire_archive.py
```

Il ajoute `Lisez-moi.txt` et `Budget.ico` au dossier construit, écrit le `.zip`
puis affiche l'empreinte SHA-256 à reporter dans `bucket/pecule.json` — et,
à chaque version soumise à Winget, dans ses manifestes de [`winget/`](winget/README.md).

**Ne fabriquez pas ce `.zip` avec le clic droit de Windows.** `Compress-Archive`
écrit les entrées de dossier sans le marqueur « répertoire » : un outil strict
y voit un fichier vide en conflit avec le dossier du même nom et refuse
l'archive, alors que Windows l'extrait sans rien signaler. Le script n'écrit
que des fichiers, et vérifie l'archive produite avant de rendre la main.

Un **installeur** Windows se fabrique de la même façon, avec
[Inno Setup 6](https://jrsoftware.org/isinfo.php) (gratuit :
`winget install JRSoftware.InnoSetup`) :

```bash
py outils/faire_installeur.py
```

Il produit `dist\Pecule-Setup.exe` — un nom **sans numéro**, pour que le lien
`…/releases/latest/download/Pecule-Setup.exe` du site mène toujours à la
dernière version — d'après la recette
[`outils/pecule.iss`](outils/pecule.iss) : installation pour l'utilisateur seul
(sans droits administrateur) dans `%LOCALAPPDATA%\Programs\Pecule`, raccourci
dans le menu Démarrer, désinstallation depuis les Paramètres de Windows. Il ne
livre que le programme : les données restent dans `%LOCALAPPDATA%\Pecule`, que
ni la mise à jour ni la désinstallation ne touchent. Si Pécule est ouvert, il
demande de le fermer au lieu de le fermer de force. L'installeur s'ajoute au
`.zip`, il ne le remplace pas : Scoop et Winget téléchargent le `.zip`.

### Couches

1. **Fondation** (`constants`, `utils`, `database`, `accords`, `erreurs`,
   `sauvegarde_externe`, `destinations`) — données de configuration,
   utilitaires et accès SQLite. Aucune dépendance vers le reste.
2. **Logique métier** (`rules`, `labels`, `recurring`, `csv_import`, `ofx_import`,
   `qif_import`, `sync`) —
   pur Python, **testable sans interface graphique**. Ne dépend que de la fondation.
3. **Interface** (`ui/`) — widgets, dialogues et vues PySide6. La fenêtre
   principale assemble cinq onglets ; trois autres vues (la notice, les
   règles automatiques et les sous-catégories) s'ouvrent en fenêtre depuis le
   menu de gauche. Aucune vue n'en instancie une autre.

---

## Données et fichiers

Depuis la **1.22.0**, les données ne vivent plus forcément à côté du programme.
`_data_dir()` (`comptesbudget/constants.py`) tranche entre deux cas :

- **S'il existe déjà un `comptes.db` à côté de l'application**, c'est celui-là
  qui sert et rien ne bouge : l'installation reste « portable », comme dans les
  versions précédentes, ou parce qu'on y a copié sa base pour un usage portable.
  C'est aussi ce qui se passe avec Scoop, dont le
  mécanisme `persist` place justement le fichier à cet endroit.
- **Sinon** — installation neuve, par l'installeur, l'archive `.zip` ou
  Winget — les données vont dans
  `%LOCALAPPDATA%\Pecule`. C'est indispensable : un gestionnaire de paquets
  remplace le dossier du programme à chaque mise à jour, et emporterait la base
  avec lui.

Les deux fichiers de données suivent ce dossier ; `Budget.ico`, lui, accompagne
le programme :

| Fichier / dossier | Contenu | Versionné ? |
|---|---|---|
| `comptes.db` | Base SQLite (opérations, budgets, règles, récurrences, réglages) | non (données personnelles) |
| `sauvegardes/` | Copies quotidiennes automatiques de la base (les 10 dernières, plus la première de chacun des 12 derniers mois) | non |
| `Budget.ico` | Icône de l'application | oui |

La sauvegarde quotidienne est effectuée **au lancement, avant l'ouverture de la
base** : même une migration ratée ne peut pas abîmer la copie du jour.

Les fichiers écrits par **📤 Exporter vers une autre installation…** (⚙️ Paramètres › Avancé) ne vivent pas là : ils vont où
vous les enregistrez, sous le nom que vous choisissez.

---

## Notes de développement

- **Module `sync.py`** : le moteur de fusion par enregistrement
  (*last-write-wins*) a été écrit pour la synchronisation avec l'ancienne
  application HTML, retirée en v1.9.5. La synchronisation automatique, elle,
  n'existe plus — mais le moteur sert toujours : c'est lui qui porte les
  boutons **📤 Exporter vers une autre installation…** et **♻️ Fusionner un export…** de ⚙️ Paramètres ›
  Avancé (`ui/main_window.py`, méthodes `action_export` et `action_import_json`).
- **Couche métier testée** : `rules`, `labels`, `recurring`, `csv_import`,
  `ofx_import`, `qif_import` et `database` s'importent et s'exécutent sans Qt. Une suite de
  tests unitaires (`tests/`) couvre le formatage, l'auto-catégorisation, les occurrences
  récurrentes, le nettoyage des libellés et les imports CSV, OFX et QIF (dédoublonnage
  compris).
  La couche UI (PySide6) est couverte par des *smoke tests* : chaque vue et
  dialogue est construit en mode « offscreen » puis rafraîchi, pour détecter
  les plantages et erreurs de câblage sans serveur d'affichage.
  Enfin, `test_compat_python.py` relit le code source pour vérifier qu'aucune
  annotation n'emploie la notation `X | Y`, réservée à Python 3.10 : elle
  ferait échouer le démarrage sur la version 3.9 annoncée en prérequis.

  ```bash
  pip install -r requirements-dev.txt
  pytest
  ```
- **Qualité** : le code passe `ruff` sur le jeu de règles *pyflakes* **F**
  (aucun import manquant, aucun nom non défini, aucun import inutilisé). Ce
  jeu doit être demandé explicitement : sans `--select F`, `ruff` ajoute ses
  règles de style par défaut, que ce code ne suit pas (instructions séparées
  par des points-virgules, notamment).

  ```bash
  ruff check --select F comptesbudget
  ```
