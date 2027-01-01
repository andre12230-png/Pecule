# Pécule

**Vos comptes et votre budget, sur votre PC Windows. Hors ligne, sans compte, sans abonnement.**

**Français** · [English](#-english--personal-accounting-and-budgeting-for-windows)

[![Téléchargements](https://badgen.net/github/assets-dl/andre12230-png/Pecule?label=t%C3%A9l%C3%A9chargements&color=green)](https://github.com/andre12230-png/Pecule/releases)
[![Dernière version](https://badgen.net/github/tag/andre12230-png/Pecule?label=version)](https://github.com/andre12230-png/Pecule/releases/latest)
[![Licence](https://badgen.net/github/license/andre12230-png/Pecule)](LICENSE)

> 📥 **Télécharger pour Windows 10/11** — [page de présentation](https://andre12230-png.github.io/Pecule/) · [installeur `Pecule-Setup.exe`](https://github.com/andre12230-png/Pecule/releases/latest/download/Pecule-Setup.exe) · [archive `.zip` sans installation](https://github.com/andre12230-png/Pecule/releases/latest)

> 📦 Ou en ligne de commande avec **[Scoop](https://scoop.sh)** : `scoop install https://raw.githubusercontent.com/andre12230-png/Pecule/main/bucket/pecule.json`
>
> 📦 Ou avec **Winget**, le gestionnaire d'applications intégré à Windows 10/11 : `winget install --id andre12230-png.Pecule` (la version proposée par Winget peut avoir quelques jours de retard sur la dernière).

> 💬 **Un problème, une idée ?** Dites-le dans le [questionnaire en ligne](https://forms.cloud.microsoft/r/gBQcGGD33d) — deux minutes, sans compte à créer, toutes les questions facultatives (n'y indiquez ni numéro de compte ni montant). Avec un compte GitHub, vous pouvez aussi [ouvrir un ticket](https://github.com/andre12230-png/Pecule/issues).

Pécule tient vos comptes bancaires et votre budget : il importe les relevés de
votre banque, classe les opérations tout seul, suit vos budgets du mois, prévoit
les échéances à venir et vous aide à pointer chaque ligne avec la banque.
Gratuit et open source.

> Version publiée : **1.43.16**. Les nouveautés de chaque version sont dans les [notes de version](https://github.com/andre12230-png/Pecule/releases).

## Vos données restent chez vous

- **Pécule ne se connecte jamais à Internet.** Dans le menu **Aide…**, « Votre avis »
  et « Mise à jour » se contentent d'ouvrir une page dans votre navigateur,
  quand vous le demandez.
- **Aucun compte à créer**, ni chez l'auteur ni ailleurs. Aucune statistique,
  aucune publicité.
- **Tout reste sur votre disque**, dans un seul dossier. Pécule copie vos
  comptes chaque jour, et « Sauvegarde externe » (menu **Mes données…**) les
  copie sur une clé USB ou un disque externe.
- **Le code est public** : chacun peut vérifier ce que fait le programme.

Le détail est sur la [page de confidentialité](https://andre12230-png.github.io/Pecule/confidentialite.html).

---

## Aperçu

[![Vidéo de présentation de Pécule (1 min 23) — cliquez pour la lancer](docs/media/video-apercu.jpg)](https://andre12230-png.github.io/Pecule/#video)

*▶ Vidéo de présentation (1 min 23), sur la page de présentation ou [sur YouTube](https://youtu.be/2Uxu9LOY1nc).*

*📸 Les nouveautés en vidéo courte sur Instagram : [@applis.gratuites](https://www.instagram.com/applis.gratuites/).*

| | |
|:---:|:---:|
| ![Tableau de bord — soldes, budgets, graphiques](docs/media/promo_1_bilan.png) | ![Budgets mensuels par catégorie](docs/media/promo_3_budget.png) |
| ![Liste des opérations](docs/media/promo_2_operations.png) | ![Prévisionnel des opérations récurrentes](docs/media/promo_4_previsionnel.png) |

*Vidéo et captures réalisées avec des données d'exemple.*

**Envie d'essayer sans utiliser vos vrais comptes ?** Importez le [relevé d'exemple](docs/exemples/releve-exemple.csv) (60 opérations fictives sur trois mois) avec la fonction d'import de Pécule. Pour passer ensuite à vos vrais comptes : créez votre compte dans « Mes comptes », puis supprimez celui de l'essai, ses opérations partent avec lui.

---

## 🇬🇧 English — personal accounting and budgeting for Windows

**Pécule** (French for "nest egg") is a free, open-source desktop application
for tracking personal bank accounts and budgets. It is built with **PySide6 (Qt)** and stores
everything in a **local SQLite** file: no account to create, no cloud, no
telemetry — your financial data never leaves your computer.

> 📥 **Download for Windows 10/11** — [installer `Pecule-Setup.exe`](https://github.com/andre12230-png/Pecule/releases/latest/download/Pecule-Setup.exe) · [`.zip`, no install](https://github.com/andre12230-png/Pecule/releases/latest) · the interface is in French only

**What it does**

- **Transactions** — filterable ledger with reconciliation (cleared/uncleared), inline editing and duplicate detection; multi-row selection lets you clear, unclear, recategorize or delete a whole batch at once (space bar or right-click), with an Undo banner after a deletion; the displayed rows export to a CSV file that opens in Excel
- **Split transactions** — share one purchase between several categories (a supermarket receipt, for instance); budgets, dashboard and category views count each part in its own category, while the amount, date and cleared status of the transaction stay unchanged
- **Attached invoices** — attach a PDF or an image to a transaction (Pécule keeps its own copy), or match a whole folder at once from the date, amount and shop name written in the file names; nothing is attached without your approval
- **Custom date range** — list the transactions between any two dates, with shortcuts (last 30 days, previous quarter, since the start of the year…); CSV export and printing follow the selection
- **Budgets** — monthly per-category budgets with progress bars and overspend alerts
- **Auto-categorisation** — user-defined rules (pattern → category) applied on import, backed by built-in patterns (CARREFOUR → Groceries, EDF → Home…) so the very first statement lands categorised; anything explicit — the bank's own category, your rules, your habits — always wins over the guess
- **Recurring & forecast** — model recurring transactions, project the coming months, and pre-generate the current month's expected entries; each one is later *completed* by the real bank line at import time instead of creating a duplicate
- **CSV, OFX and QIF import** — French bank statement exports; CSV columns are matched by name, so no bank-specific setup (semicolon-separated, windows-1252 or UTF-8). OFX statements are read in both flavours of the format (1.x SGML and 2.x XML), deferred-debit card statements included; QIF files exported from another program are read as well. Imported entries are marked as cleared — a statement only carries transactions the bank has already processed — unless the file itself provides a "Pointage" column (BPCE), which then has the final say. When nothing can be read, the report says why: comma separator, unrecognised column names, or dates outside DD/MM/YYYY
- **Multiple accounts** — track several bank accounts in one file; the account picker drives the whole window. Transactions, budgets, forecast and opening balance belong to each account, while auto-categorisation rules and categories are shared
- **Archiving** — set aside older transactions so lists and period pickers stay short. Nothing is deleted: archived entries stay in the database, and their total rolls into the opening balance, so the displayed balance never changes. A checkbox brings them back, and archiving can be undone
- **Reports** — printable / PDF monthly report, dashboard with KPIs and charts (including a month-end balance line, actual vs forecast), global search
- **Export & restore** — write everything (transactions, rules, budgets, recurring entries, settings) to a JSON file, and merge it back later: on restore the most recent version of each record wins, so nothing newer than the file is overwritten
- **Automatic daily backup** of the database

**Install**

On Windows, the simplest way is the installer:
**[download `Pecule-Setup.exe`](https://github.com/andre12230-png/Pecule/releases/latest/download/Pecule-Setup.exe)**
(always the latest version), run it and follow the wizard. No admin rights
are needed, and uninstalling never deletes your data. Windows may show a
SmartScreen warning because the program is not code-signed: click
*More info*, then *Run anyway*.

Occasionally, Windows Defender (or another antivirus) may wrongly flag the
installer or the `.zip` as a threat. This is a known false positive with
unsigned programs packaged with PyInstaller, and each new version can be
caught again for a few days. You can check the file yourself on
[VirusTotal](https://www.virustotal.com), and if it happens to you, please
[open an issue](https://github.com/andre12230-png/Pecule/issues): the false
alert gets reported to Microsoft, which then clears it for everyone.

Prefer not to install anything? Take the `.zip` from the
[latest release](https://github.com/andre12230-png/Pecule/releases/latest),
unzip it anywhere and run `Pecule.exe`. Either way your data lives in
`%LOCALAPPDATA%\Pecule`; for a truly portable copy (USB stick), close Pécule
and copy your `comptes.db`, along with the `pieces` folder (attached invoices)
if there is one, next to `Pecule.exe`. Or install via [Scoop](https://scoop.sh):

```bash
scoop install https://raw.githubusercontent.com/andre12230-png/Pecule/main/bucket/pecule.json
```

From source (any OS):

```bash
pip install PySide6
py pecule.py
```

Or with **Winget**, the package manager built into Windows 10/11 (the Winget
version may lag a few days behind the latest release):

```bash
winget install --id andre12230-png.Pecule
```

Requires Python ≥ 3.9 (developed and tested on 3.13 / 3.14). Licensed under
**MIT**. Runs on Windows 10/11. Developer notes (in French):
[DEVELOPPEMENT.md](DEVELOPPEMENT.md).

**How it is made:** Pécule is a one-person project. Its code is written by
[Claude Code](https://claude.com/claude-code), Anthropic's AI coding assistant,
under the direction of the author, who decides what gets built, tries every
version on real household accounts before releasing it, and answers every user
message personally.
Every change goes through more than a thousand automated tests.

> ℹ️ **Note:** the user interface, the built-in manual and the rest of this
> README are in **French**. The CSV importer is tuned for French bank exports.
> Contributions towards internationalisation are welcome — see
> [Issues](https://github.com/andre12230-png/Pecule/issues).
>
> 💬 **Feedback and problem reports** are welcome through a short
> [online questionnaire](https://forms.cloud.microsoft/r/gBQcGGD33d) (in French,
> no account needed) or in the [Issues](https://github.com/andre12230-png/Pecule/issues).

---

## Fonctionnalités

Le menu de gauche donne accès aux cinq écrans :

| Écran | Rôle |
|---|---|
| **Bilan** | Tableau de bord : soldes, indicateurs, alertes budget, graphiques, plus grosses dépenses |
| **Opérations** | Liste filtrable des transactions avec le solde après chaque ligne et un récapitulatif en bas, pointage, édition, doublons |
| **Budget** | Budgets par catégorie avec barres de progression |
| **Catégories** | Exploration par catégorie, avec le détail de chacune, recatégorisation en masse |
| **Prévisionnel** | Opérations récurrentes, projection des prochains mois et **génération des échéances du mois** |

**Importer un relevé** et **Nouvelle opération** sont en haut de chaque écran, à
droite de son titre.

Sous les écrans, le menu de gauche range les outils en deux groupes :

- **Outils** : **Rechercher** (Ctrl+F) ; **Imprimer…** ; **Mes données…**, qui
  réunit la sauvegarde externe, l'archivage et **Mettre au propre** (catégories,
  sous-catégories, libellés, doublons).
- **Réglages** : **Règles auto** (catégorisation automatique, motif →
  catégorie) ; **Mes comptes** ; **Paramètres** ; **Aide…**, avec la **Notice**
  (mode d'emploi et glossaire).

En détail : **import CSV, OFX et QIF** des relevés bancaires (BPCE / CM / CA / LCL,
encodage windows-1252), **harmonisation** des catégories et libellés,
**recherche globale** (Ctrl+F), **Imprimer…** (rapport du mois, opérations
affichées, Bilan avec ses graphiques ; aperçu et PDF),
**export CSV** des opérations affichées (pour Excel),
**export de toutes vos données vers une autre installation**, et **sauvegarde
quotidienne automatique** de la base, plus la **Sauvegarde externe** sur
clé USB ou disque externe, avec un rappel quand la dernière date.

### Dès le premier relevé

Un nouvel utilisateur n'a ni règle ni historique : l'import s'en charge seul.

- Les opérations importées sont **pointées** — un relevé ne porte que des
  opérations déjà passées en banque —, donc le solde du Bilan est juste
  immédiatement, sans avoir à cliquer ligne à ligne. Les relevés qui portent
  eux-mêmes une colonne **Pointage** (BPCE) gardent la main : ce qu'ils
  annoncent « en attente » reste non pointé.
- Elles sont **classées d'après leur libellé** (CARREFOUR → Alimentation,
  EDF → Logement…). Ce qui est explicite passe d'abord — catégorie fournie par
  la banque, vos règles, vos habitudes ; la reconnaissance par motif ne comble
  que ce qui resterait « Non classé ».
- Si rien ne s'importe, le compte rendu **dit pourquoi** : colonnes séparées
  par des virgules, colonnes portant d'autres noms, ou dates hors du format
  JJ/MM/AAAA — avec la manœuvre à faire dans le tableur. Un tableur, un PDF ou
  un export JSON déposé sur la fenêtre reçoit lui aussi son explication.
- **Premier lancement** : le bouton « Importer mon premier relevé… » lit votre
  relevé, puis demande le solde du compte au jour de sa dernière opération ;
  Pécule en déduit seul la date et le solde de départ.
- Sinon, Paramètres propose la **date du jour** à un compte neuf sans
  opération (on y tape le solde lu aujourd'hui à la banque), et le Bilan prévient tant que le **solde de départ** n'est pas
  renseigné — ou quand des opérations plus anciennes que cette date restent
  hors du calcul du solde. Il propose alors de reculer la date, en calculant
  le solde de départ qui laisse le solde du jour inchangé.

### Au quotidien

- **Pointer plusieurs lignes d'un coup** : sélection multiple dans la liste
  (Maj+clic, Ctrl+clic, Ctrl+A), puis <kbd>barre d'espace</kbd> ou clic droit.
  La touche <kbd>Suppr</kbd> porte elle aussi sur toute la sélection.
- **Reclasser plusieurs lignes d'un coup** : même sélection, puis clic droit
  → « Changer la catégorie de ces N opérations… ».
- **Annuler une suppression** : après une suppression, un bandeau propose
  « ↩ Annuler la suppression » et remet les lignes telles qu'elles étaient.
- **Exporter vers Excel** : le bouton 📤 Exporter de l'écran Opérations
  enregistre les lignes affichées (filtres et tri compris) dans un CSV qui
  s'ouvre d'un double-clic dans Excel ou LibreOffice.
- **Ventiler une opération** entre plusieurs catégories (un ticket de
  supermarché : alimentation, hygiène, maison…) : clic droit → « ✂ Ventiler
  entre plusieurs catégories… ». Budgets, Bilan et Catégories comptent chaque
  part dans sa catégorie ; le montant et le pointage de l'opération ne changent pas.
- **Joindre une facture** à une opération : clic droit → « 📎 Joindre une
  facture… », ou **📎 Rapprocher des factures** pour relier tout un dossier
  d'après la date, le montant et le magasin écrits dans le nom des fichiers.
- **Période au choix** dans l'écran Opérations : « 📅 Du … au … », avec des
  raccourcis (30 derniers jours, trimestre précédent…) ; l'export et
  l'impression suivent.
- **Détail d'une ligne du Bilan** : un clic droit sur une catégorie, une source
  de revenus, une grosse dépense qui regroupe plusieurs opérations ou le bandeau
  de l'encours carte affiche les opérations qui la composent.
- **Courbe du solde** : sur le Bilan, le solde en fin de mois sur douze mois,
  en trait plein pour ce qui est constaté, en pointillés pour ce qui est prévu.
- **Vos propres catégories** : le champ Catégorie s'écrit librement — tapez
  « Animaux », elle est créée, colorée et budgétable comme les autres.
- **Et aussi** : thème clair ou sombre, au choix dans Paramètres ; une échéance
  du Prévisionnel peut être sautée « cette fois-ci » ; les règles automatiques ne
  remplacent jamais une catégorie corrigée à la main ; un rappel apparaît quand
  la dernière sauvegarde externe date de plus de 30 jours ; une seule fenêtre à
  la fois sur un même fichier de données.

### Mettre à jour

**Avec l'installeur** : fermez Pécule et lancez le nouveau
`Pecule-Setup.exe`. Il remplace le programme sans toucher à vos données,
rangées à part dans `%LOCALAPPDATA%\Pecule` ; s'il trouve Pécule ouvert, il
demande de le fermer.

**Avec l'archive `.zip`** : décompressez la nouvelle version où vous voulez
(par-dessus l'ancienne, c'est le plus simple) et lancez son `Pecule.exe` : vos
données, rangées dans le même dossier, sont retrouvées toutes seules.
L'installeur et l'archive partagent ce dossier : on passe de l'un à
l'autre sans rien faire. Avec Scoop, `scoop update pecule` suffit ; avec
Winget, `winget upgrade --id andre12230-png.Pecule`.

**En usage portable** (un `comptes.db` à côté de `Pecule.exe` : installations
commencées avant la 1.22, ou rendues portables en y copiant sa base),
décompressez la nouvelle version **par-dessus** votre dossier Pécule : l'archive
ne contient ni `comptes.db` ni le dossier `sauvegardes`, vos opérations ne
peuvent donc pas être écrasées. Si vous lancez le nouvel exécutable **depuis un
autre dossier** (celui des téléchargements, par exemple), il ne trouve pas
votre fichier de données et ouvre celui de `%LOCALAPPDATA%\Pecule`, vide.
Rien n'est perdu — Pécule indique alors où il range ses données et propose de
**reprendre** le `comptes.db` de votre ancienne installation, qui est copié
sans être touché.
La reprise reste accessible par **Mes données… › Reprendre un fichier** tant que
l'installation est vide.

Une version plus ancienne peut relire une base récente sans l'abîmer : ce
qu'elle ne comprend pas, elle le laisse en place, et la version récente le
retrouve à la réouverture.

### Plusieurs comptes

Depuis la 1.24.0, Pécule suit **plusieurs comptes bancaires** dans un même
fichier. Une liste **Compte** apparaît en haut du menu de gauche dès
qu'il existe au moins deux comptes ; le compte choisi commande tout l'écran
(bilan, opérations, budget, prévisionnel, rapport, recherche). Le bouton
**Mes comptes** permet d'en ajouter, d'en renommer et d'en supprimer. Le lien
**Soldes des comptes**, sous la liste, donne, compte par compte, le solde en banque, le
non pointé, le solde comptable et la date du dernier pointage, puis le total.

| | Propre à chaque compte | Commun à tous les comptes |
|---|---|---|
| | Opérations, budgets, prévisionnel, solde et date de départ | Règles automatiques, catégories, sous-catégories, libellés harmonisés |

Une base créée avant la 1.24.0 est reprise telle quelle : tout est rattaché à
un compte « Compte courant » créé au premier lancement, qui hérite du solde et
de la date de départ enregistrés. Qui n'a qu'un seul compte ne voit aucun
changement — la liste reste cachée.

### Archiver les opérations anciennes

L'outil **Archiver** (menu **Mes données…**) met de côté les opérations antérieures à une date, sur
un compte ou sur tous à la fois. **Rien n'est supprimé** : les opérations
archivées restent dans la base, mais sortent des listes, des graphiques, des
périodes proposées et des outils. Une case **Voir les archives** les réaffiche,
et **↩ Tout rétablir** annule l'archivage.

Le solde ne change pas : le total des opérations archivées rejoint le solde de
départ, qui se décale au lendemain de la coupure — comme une banque qui ouvre
un relevé sur un solde reporté. La date proposée par défaut est la fin de la
dernière année entièrement plus vieille que trois ans, pour que les années
restent entières et comparables.

### Saisir d'avance les échéances du mois

Le bouton **📅 Générer les échéances du mois** (écran Prévisionnel) crée en une
fois les opérations attendues du mois d'après vos récurrences. Elles sont
enregistrées **non pointées** et marquées ⏳ : elles apparaissent dans la liste
et dans « ce qui est prévu », mais ne pèsent pas sur le solde en banque.

À l'import du relevé, chacune est **complétée** par la ligne réelle de la banque
— date, montant, libellé d'origine, référence, pointage — au lieu de créer un
doublon, avec une tolérance de 7 jours et deux modes de reconnaissance : même
montant, ou libellé concordant (pour les factures à montant variable). Votre
libellé et votre catégorie sont conservés.

Le Bilan résume tout cela dans son bandeau du mois : **où le compte finira le
mois** (le verdict), puis, sous **🗓 Ce mois-ci**, les sorties et les entrées
encore à venir.

### Transférer vos données vers une autre installation

Deux boutons de **Paramètres**, partie « Avancé », servent à transférer
toutes vos données vers une autre installation de Pécule, ou à fusionner deux
installations. Pour une simple sauvegarde, préférez **Sauvegarde externe**
(menu **Mes données…**), qui copie vos données sur une clé USB ou un disque externe et
vérifie la copie :

- **📤 Exporter vers une autre installation…** écrit dans le fichier de votre choix la **totalité**
  de ce que contient le compte : opérations (avec les parts des opérations
  ventilées), règles, budgets, récurrences, factures jointes et réglages
  (solde et date de départ compris).
- **♻️ Fusionner un export…** relit un tel fichier et le **fusionne** avec vos
  données au lieu de les écraser : pour chaque opération, règle ou récurrence,
  c'est la version la plus récente qui l'emporte, de même pour les réglages
  de chaque compte (solde de départ, archivage). Rien de plus récent que le
  fichier n'est perdu, et les suppressions sont propagées.

C'est ce qui permet de transporter ses données vers un autre ordinateur, ou de
récupérer un état ancien sans repartir de zéro.

---

## Comment Pécule est fait

Pécule est le projet d'une seule personne, qui n'écrit pas le code elle-même :
**le code est écrit par [Claude Code](https://claude.com/claude-code)**,
l'assistant de programmation de la société Anthropic, sous la direction de
l'auteur. L'auteur décide de ce qui est construit, essaie chaque version sur ses
propres comptes avant de la publier, et répond lui-même aux messages des
utilisateurs. Chaque modification passe par plus d'un millier de tests
automatiques.

Pour lancer Pécule depuis son code, construire l'exécutable ou comprendre
comment le projet est organisé : [DEVELOPPEMENT.md](DEVELOPPEMENT.md).

---

## Licence

Distribué sous licence **MIT** — voir le fichier [`LICENSE`](LICENSE). Vous êtes
libre d'utiliser, modifier et redistribuer ce logiciel, y compris à des fins
commerciales, à condition de conserver la mention de copyright.

> ⚠️ **Confidentialité** : aucune donnée personnelle n'est incluse dans ce dépôt.
> La base `comptes.db` est créée vide au premier lancement et reste sur votre
> machine. Elle n'est jamais versionnée (voir `.gitignore`).
