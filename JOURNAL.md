## 05-11-2026 — Version 1.42.9 installée sur le poste de développement

**Fait.** Numéro passé à 1.42.9 (`constants.py`, `Lisez-moi.txt` ; commit `8066da5`) pour installer T03, T06, U04 et le libellé détaillé des relevés à deux colonnes de libellé. Contrôle avant livraison : 1 106 tests sur 1 106, numéro à ses trois emplacements, confidentialité (194 fichiers), traduction de Qt, Ruff, notice ; deux points à voir acceptés (journal écrit après l'installation ; rappel « Échéances du mois » du pilote, dû aux données d'essai). Exe construit sans le .bat ; les corrections prouvées dans le code embarqué (8 noms attendus sur 8) ; essai à part sur une base fictive : « Pécule — v1.42.9 ». Installé : ancien programme renommé `Pecule.exe.avant-1.42.9`, `_internal` recopié (robocopy code 1). Empreinte SHA-256 de `comptes.db` identique avant et après ; lancé depuis son dossier : titre « Pécule — v1.42.9 — Compte courant », fermeture normale, pas d'`erreurs.log`.
**Pourquoi.** Demande de l'auteur, rien publié.
**Reste.** Deux réserves dans le dossier (avant-1.42.8 et avant-1.42.9) : ménage à proposer. Restent T07 et fin de T08, U05, U06, versions de construction.

## 05-11-2026 — Version 1.42.11 installée : la Recherche globale applique enfin le montant exact

**Fait.** Constaté par l'auteur dans la 1.42.10 : la Recherche globale ramenait toujours 151,03 € pour « 1,03 ». Elle filtrait à sa façon (« tous les mots dans le texte préparé ») au lieu d'appeler la règle commune `recherche.correspond` ; seul l'onglet Opérations en profitait. Les tests de la veille ne visaient que la fonction, pas les fenêtres. Correction : `correspond` accepte le texte déjà préparé, la Recherche globale l'appelle (plus aucun filtrage maison dans le code). Deux tests tapent la saisie dans les vraies fenêtres (le test de la Recherche globale échouait avant la correction). Annotation rendue compatible Python 3.9 (le contrôle l'a bloquée). 1 117 tests sur 1 117 ; contrôle avant livraison vert, trois points à voir acceptés (journal après installation, rappel d'échéance du pilote, notice déjà juste). Exe 1.42.11 : appel de `correspond` prouvé dans le module embarqué. Installé (réserve `Pecule.exe.avant-1.42.11`), empreinte de `comptes.db` identique, titre « v1.42.11 ». **Vérifié à l'écran** dans l'exe installé : « 1,03 » → « 4 opérations trouvées — total -4,12 € ».
**Pourquoi.** Retour de l'auteur après installation ; leçon : un comportement visible se teste dans la fenêtre, pas seulement dans la fonction.
**Puis.** Réserve avant-1.42.10 mise à la Corbeille avec l'accord de l'auteur ; avant-1.42.11 reste seule.
**Reste.** Rien publié.

## 05-11-2026 — Version 1.42.10 installée sur le poste de développement

**Fait.** Numéro passé à 1.42.10 (`constants.py`, `Lisez-moi.txt` ; commit `87bb6a1`) pour installer la recherche d'un montant exact. Contrôle avant livraison : 1 115 tests sur 1 115, numéro à ses trois emplacements, notice, confidentialité (195 fichiers), traduction de Qt, Ruff ; deux points à voir acceptés (journal écrit après l'installation ; rappel « Échéances du mois » du pilote, dû à ses données d'essai). Exe construit sans le .bat (version de fichier 1.42.10) ; corrections prouvées dans le code embarqué (`recherche` : `_RE_MONTANT`, `sans_montant` ; `csv_import` : `iLibDetail`, `libelle_origine`, `k_det`). Installé : ancien programme renommé `Pecule.exe.avant-1.42.10`, `_internal` recopié (robocopy code 1). Empreinte SHA-256 de `comptes.db` identique avant, après l'installation et après un lancement ; titre « Pécule — v1.42.10 — Compte courant », fermeture normale, pas d'`erreurs.log`.
**Pourquoi.** Demande de l'auteur : voir la correction de la recherche dans l'appli.
**Puis.** Réserves avant-1.42.8 et avant-1.42.9 mises à la Corbeille avec l'accord de l'auteur ; avant-1.42.10 reste seule.
**Reste.** Rien publié.

## 05-11-2026 — Recherche : montant exact

**Fait.** Chercher « 1,03 » ou « 1,03 € » trouvait aussi une dépense de 151,03 € : la saisie était cherchée n'importe où dans le texte. Un mot de la forme d'un montant avec centimes (1,03 ou 1.03) ne trouve plus que les opérations de ce montant exact (valeur absolue, comme avant), ou un libellé ou une note qui l'écrit tel quel. Un nombre sans centimes et les mots cherchent comme avant ; le menu « Dans » (libellé, note) n'est pas touché. Onglet Opérations et Recherche globale, qui partagent `recherche.py`. Notice complétée. Tests d'abord (5 sur 9 échouaient), 1 115 tests sur 1 115 ; essai en lecture seule sur la base de l'auteur : la saisie « 1,03€ » ne ramène plus que les quatre opérations de ce montant. Commit local `0812b09`.
**Pourquoi.** Demande de l'auteur, constatée dans la Recherche globale.
**Reste.** Pas encore dans un exe : la 1.42.9 a été construite juste avant.

## 05-11-2026 — Import CSV : libellé détaillé gardé

**Fait.** Les relevés CSV à deux colonnes de libellé (Caisse d'Épargne et autres BPCE : « Libelle simplifie », puis « Libelle operation ») perdaient la seconde : une commission arrivait en « FRAIS BANCAIRES » sans son détail « COM CB INT … », et aucune règle ni recherche ne pouvait s'appuyer dessus. Le libellé simplifié reste le libellé affiché ; le détail va dans le libellé d'origine (`libelle_op`), que lisent les règles et la recherche. Une seconde clé de doublon sur ce détail évite qu'une opération importée puis renommée soit doublée à la réimportation. Tests d'abord (2 sur 7 échouaient). Preuves : le code de la veille plus cette seule correction, 1 098 tests sur 1 098 ; l'état actuel du dossier (avec T06/U04), 1 106 sur 1 106 ; neuf vrais relevés réimportés dans une copie de la base de l'auteur, 0 opération nouvelle, 56 reconnues. Code entré dans `54b13c9` avec T06/U04 (même fichier), tests dans `7d7bdf2`.
**Pourquoi.** Demande de l'auteur : une règle sur le mot du libellé détaillé ne trouvait rien, parce que l'import jetait la colonne qui le porte.
**Reste.** Pas dans un exe. Les opérations déjà en base ne reçoivent pas leur détail (l'import ne réécrit pas une ligne reconnue). À faire, demandé le même jour : chercher un montant exact (« 1,03 » trouve aussi 151,03).

## 05-11-2026 — Audit indépendant : T06 et U04 corrigés (imports)

**Fait.** T06 : le garde des doublons passait chaque nouvelle ligne deux fois en paramètre de sa requête ; au-delà d'environ 16 000 lignes, SQLite refusait (« too many SQL variables ») et l'import entier était annulé. Les nouveaux identifiants passent maintenant par une table temporaire (propre à la connexion, jamais écrite dans la base), et une borne de dates sur l'index garde la recherche rapide : 20 000 lignes vérifiées en environ une seconde. U04 : le compte rendu d'import cite chaque ligne écartée telle qu'écrite dans le fichier, avec son motif (« date illisible », « montant illisible », « aucun montant »), pour les relevés CSV, OFX et QIF ; les cinq premières dans le message, toutes, rangées par fichier, derrière « Afficher les détails… », d'où l'on peut les copier. Les six compteurs du résultat d'import restent un tuple de six nombres ; la liste des lignes écartées est rangée à côté. Notice complétée. Tests : un filet commun fait désormais échouer tout test qui ouvre une boîte attendant un clic (la suite restait figée sans rien dire) ; deux anciens tests adaptés pour lire la nouvelle boîte. Tests d'abord, 1 106 tests sur 1 106 ; image de la boîte regardée sur un relevé fictif. Commit local `54b13c9`, pas d'exe.
**Pourquoi.** Chantier « imports » du rapport d'audit.
**Reste.** Pas encore dans un exe. Le commit a emporté aussi le changement « libellé détaillé » d'une autre séance, présent dans le même fichier ; ses tests ont suivi dans `7d7bdf2`. Restent T07 et fin de T08, U05, U06, versions de construction.

## 04-11-2026 — Audit indépendant : T03 corrigé (export vers une autre installation)

**Fait.** L'export vers une autre installation emporte maintenant aussi les correspondances de libellés, les catégories masquées et l'encours carte annoncé par le dernier relevé de chaque compte (nouvelle partie facultative `reglages_partages` du fichier JSON). Règle de fusion choisie par l'auteur, « ne rien écraser » : les correspondances du fichier s'ajoutent sans remplacer celles du poste ; ses catégories masquées ne s'appliquent que si le poste n'en masque aucune ; pour l'encours, le relevé le plus récent l'emporte, compte par compte (un compte inconnu est ignoré). Une partie abîmée (forme fausse, montant infini ou illisible, date illisible) est refusée avant toute écriture. Les préférences du poste (apparence, taille du texte, compte affiché, rappels) restent locales. Compatibilité : les anciens fichiers sont acceptés, et les anciennes versions ignorent la nouvelle partie (elles ne contrôlent pas le numéro de version). Base de données inchangée. Notice complétée. Tests d'abord (7 sur 9 échouaient), 1 091 tests sur 1 091 ; aller-retour sur une copie de la base de l'auteur (opérations et comptes en nombre identique, correspondances identiques ; base d'origine inchangée, empreinte vérifiée). Commit local `ad769fe`, pas d'exe.
**Pourquoi.** Chantier B du rapport ; il touche au format d'échange, d'où la règle présentée et choisie avant le code.
**Reste.** Pas encore dans un exe. Limite connue de la règle : une correspondance retirée sur un poste n'est pas retirée sur l'autre. Restent T06 et U04, T07 et fin de T08, U05, U06, versions de construction.

## 04-11-2026 — Version 1.42.8 installée sur le poste de développement

**Fait.** Numéro passé à 1.42.8 (`constants.py`, `Lisez-moi.txt` ; commit `df39f27`) pour installer les corrections rapides de l'audit faites depuis la 1.42.7 : T02, T04, U01, U07, U02, partie rapide de T08, U03. Contrôle avant livraison : 1 082 tests sur 1 082, notice à jour, confidentialité (191 fichiers), traduction de Qt, Ruff, numéro à ses trois emplacements ; deux points à voir acceptés (journal écrit après l'installation ; rappel « Échéances du mois » du pilote, dû aux données d'essai). Exe construit sans le .bat ; les dix corrections du jour prouvées dans le code embarqué ; essai à part sur une base fictive : « Pécule — v1.42.8 ». Installé : ancien programme renommé `Pecule.exe.avant-1.42.8`, `_internal` recopié (robocopy code 1). Empreinte SHA-256 de `comptes.db` identique avant et après ; lancé depuis son dossier : titre « Pécule — v1.42.8 — Compte courant », fermeture normale, pas d'`erreurs.log`.
**Pourquoi.** Demande de l'auteur : profiter des corrections et les essayer avant les chantiers, sans rien publier.
**Puis.** Réserve avant-1.42.7 mise à la Corbeille avec l'accord de l'auteur (vérifiée dedans) ; avant-1.42.8 reste seule.
**Reste.** Rien publié.

## 04-11-2026 — Audit indépendant : U03 corrigé, corrections rapides terminées

**Fait.** Onglet Budget : le seul bouton « Définir / modifier le budget » reprenait la ligne choisie ; budgéter une catégorie absente du tableau demandait d'abord de cliquer dans le vide, ce que seule la notice disait. Deux boutons maintenant : « ➕ Ajouter un budget… » demande toujours la catégorie, puis le montant ; « ✏️ Modifier le budget… » porte sur la ligne choisie et reste grisé sans elle (le double-clic modifie toujours la ligne). Notice mise à jour. Tests d'abord (2 qui échouaient), deux anciens tests adaptés ; images regardées en clair et en sombre ; 1 082 tests sur 1 082, Ruff F sans remarque. Commit local `e961aa8`, pas d'exe. Avec U03, les huit corrections rapides du rapport sont faites (T01, T02, T04, U01, U07, U02, partie rapide de T08, U03, imports des tests).
**Pourquoi.** Dernière correction rapide de l'ordre du rapport.
**Reste.** Pas encore dans un exe : tout ce qui suit la 1.42.7. Restent les chantiers du rapport : T03 (transfert JSON fidèle, touche au format d'échange : à présenter avant), T06 et U04 (gros imports, lignes rejetées), T07 et la fin de T08 (réactivité, à mesurer), U05 (formulaires sur portable), U06 (progression des traitements longs), versions de construction.

## 04-11-2026 — Audit indépendant : T08 en partie corrigé

**Fait.** Les deux corrections rapides de T08. Après un pointage, un classement ou une saisie, la vue Opérations se remettait à jour, puis la fenêtre principale la rechargeait une seconde fois : elle ne le fait plus, sauf si la période affichée a changé. En route, un piège évité : un clic dans la colonne de pointage corrigeait la copie en mémoire sans savoir que pointer une échéance prévue la confirme aussi ; seul le second rechargement rattrapait l'écran. Le pointage relit donc la base, une fois. Classement en masse : l'ensemble des identifiants choisis est construit une fois, et non pour chaque opération parcourue. Mesure sur 10 000 opérations fictives : un pointage passe d'environ 1,37 s à 1,06 s. Tests d'abord (3 qui échouaient), 1 080 tests sur 1 080, Ruff F sans remarque. Commit local `1aa7dae`, pas d'exe.
**Pourquoi.** Suite de l'ordre du rapport (point 6 de ses corrections rapides).
**Reste.** Pas encore dans un exe. Les deux autres points de T08 (recherche lancée après une courte pause de frappe, calculs mensuels du Bilan mis en commun) vont avec T07 dans le chantier de réactivité, à mesurer avant et après. Restent T03, T06, T07, U03 à U06.

## 04-11-2026 — Audit indépendant : U02 corrigé

**Fait.** Recherche globale : au-delà de 500 résultats, seuls les 500 plus récents sont affichés ; recherche vide, rien ne le disait, et un tri par colonne ne porte que sur ces lignes. Le bas de la fenêtre le dit maintenant toujours, tri compris ; ce texte passe à la ligne au lieu d'élargir la fenêtre (largeur minimale 388 px, 525 avant ; images regardées à 1 000 et 600 px). Modifier une opération ne se faisait qu'au double-clic : bouton « ✏ Modifier… » (actif quand une ligne est choisie) et touche Entrée sur la liste, comme dans l'onglet Opérations ; Entrée dans le champ de recherche relance toujours la recherche. La limite de 500 elle-même est gardée (réactivité de la frappe). Notice complétée. Tests d'abord (4 qui échouaient), 1 076 tests sur 1 076, Ruff F sans remarque. Commits locaux `62a6c14` et `01a0470`, pas d'exe.
**Pourquoi.** Suite de l'ordre du rapport.
**Reste.** Pas encore dans un exe. Écarté pour l'instant : trier tout l'historique avant de limiter, ou paginer (piste « à terme » du rapport). Restent T03, T06 à T08, U03 à U06.

## 04-11-2026 — Audit indépendant : U07 corrigé

**Fait.** Les quatre bandeaux d'alerte du Bilan (budget, solde de départ, opérations hors solde, sauvegarde externe) avaient un lien cliquable à la souris seulement. On y arrive maintenant par Tab, le lien est sélectionné dès l'arrivée et Entrée l'active comme un clic. Deux constats en route : avec le seul réglage de Qt, un premier Tab s'arrêtait sur le bandeau sans rien montrer (0 pixel changé) et il en fallait un second pour atteindre le lien ; puis, une fois le lien sélectionné, seul un mince pointillé le signalait. D'où une petite classe `_AlerteAvecLien` (lien sélectionné dès l'arrivée) et un cadre épais aux couleurs des liens du thème quand le bandeau a le focus, texte immobile. Tests d'abord (4 réglages, puis arrivée par Tab et Entrée) ; essai réel en clair et en sombre (un Tab depuis un champ, puis Entrée : sauvegarde lancée ; images regardées) ; 1 071 tests sur 1 071, Ruff F sans remarque. Commit local `ccb655c`, pas d'exe.
**Pourquoi.** Suite de l'ordre du rapport.
**Reste.** Pas encore dans un exe. Non couvert : un lecteur d'écran réel (Narrateur, NVDA), l'ordre des Tab dans tout le Bilan. Restent T03, T06 à T08, U02 à U06.

## 04-11-2026 — Audit indépendant : U01 corrigé

**Fait.** Depuis Catégories et la Recherche globale, modifier une opération en cochant « 🧠 Mémoriser » ou « Opération récurrente » enregistrait l'opération mais ignorait ces deux demandes, sans un mot ; seul l'écran Opérations les traitait. La création de la règle et de la récurrence est déplacée dans un fichier commun (`comptesbudget/ui/suites_saisie.py`), appelé par les trois écrans : mêmes messages, même question avant d'appliquer la règle à l'historique, même avertissement si l'une échoue. Test d'abord, un par écran (Catégories et Recherche échouaient) ; un ancien test pointé vers le fichier commun ; 1 066 tests sur 1 066, Ruff F sans remarque. Commit local `c145ad1`, pas d'exe.
**Pourquoi.** Suite de l'ordre du rapport ; un seul endroit pour ce traitement, comme le recommandait l'audit.
**Reste.** Pas encore dans un exe ; pas vu à l'écran (seulement les tests, avec la vraie fenêtre de saisie). Restent T03, T06 à T08, U02 à U07.

## 04-11-2026 — Audit indépendant : T02 et T04 corrigés

**Fait.** T02 : avant une fusion, chaque opération, récurrence ou budget du fichier doit appartenir à un compte présent dans le fichier ou dans la base ; sinon le fichier entier est refusé, sans rien modifier (« … rattaché à un compte inconnu »). Les anciens exports sans compte restent acceptés. T04 : un montant CSV ou QIF de centaines de chiffres (l'infini) est illisible ; même chose, en plus de ce que relevait l'audit, pour un montant OFX « inf », « nan » ou « 1e400 », que `float()` acceptait. La ligne est écartée et comptée parmi les illisibles. Trois imports inutilisés retirés de tests anciens (point 8 du rapport). Tests d'abord (11 qui échouaient), un ancien test vérifié sans changement ; 1 062 tests sur 1 062, Ruff F sans remarque. Commit local `547b97f`, pas d'exe.
**Pourquoi.** Suite de l'ordre du rapport, après les deux P1.
**Reste.** Pas encore dans un exe. Non couvert : un vrai relevé de banque avec ces valeurs (seulement des fichiers fictifs). Restent T03, T06 à T08, U01 à U07.

## 04-11-2026 — Version 1.42.7 installée sur le poste de développement

**Fait.** Numéro passé à 1.42.7 (`constants.py`, `Lisez-moi.txt` ; commit `936fcbb`) pour installer T01 et T05. Contrôle avant livraison : 1 050 tests sur 1 050, confidentialité (190 fichiers), traduction de Qt, Ruff, numéro à ses trois emplacements ; trois points à voir acceptés (journal écrit après l'installation ; notice et README relus, déjà justes ; rappel « Échéances du mois » au démarrage du pilote, dû aux données d'essai). Exe construit sans le .bat ; corrections prouvées dans l'exe (noms cherchés dans le code embarqué) ; essai à part sur une base fictive : fenêtre « Pécule — v1.42.7 ». Installé : ancien programme renommé `Pecule.exe.avant-1.42.7`, `_internal` recopié (robocopy code 3, normal). Empreinte SHA-256 de `comptes.db` identique avant et après. Lancé depuis son dossier : titre « Pécule — v1.42.7 — Compte courant », fermeture normale, pas d'`erreurs.log`.
**Pourquoi.** Demande de l'auteur : profiter des corrections tout de suite, sans rien publier.
**Puis.** Réserves avant-1.42.5 et avant-1.42.6 mises à la Corbeille avec l'accord de l'auteur (vérifiées dedans) ; avant-1.42.7 reste seule.
**Reste.** Rien publié.

## 04-11-2026 — Audit indépendant : T01 et T05 corrigés

**Fait.** T01 : fusionner un ancien export n'écrase plus les budgets plus récents d'un autre compte ; la décision se prend compte par compte (fichier plus récent, compte sans budget ou compte rétabli), quel que soit le compte affiché, et la date des budgets ne recule plus. T05 : la fenêtre de saisie écrit dans la base au clic sur « Enregistrer », avant de se fermer ; si l'écriture échoue, un message en français s'affiche et la saisie reste dans la fenêtre pour réessayer. Vaut pour l'ajout, la modification (Opérations, Catégories, Recherche globale) et le virement ; une règle ou une récurrence qui échoue ensuite est signalée (« L'opération est bien enregistrée, mais… »). Tests d'abord (`tests/test_audit_04_11.py`, 7 qui échouaient), deux anciens tests adaptés à la nouvelle façon d'écrire, puis 1 050 tests sur 1 050 ; Ruff F sans remarque. Essai sur une base d'essai réellement verrouillée par un autre programme : fenêtre gardée ouverte, saisie intacte, enregistrement au second essai. Commit local `52c1efb`, pas d'exe.
**Pourquoi.** Les deux P1 du rapport, choisis en premier : une donnée corrigée modifiée en silence (T01), une saisie perdue lors d'un incident (T05).
**Reste.** Pas encore dans un exe. Non couvert : un vrai disque plein, l'allure du message à l'écran. Restent du rapport : T02 à T04, T06 à T08, U01 à U07 et le P3.

## 04-11-2026 — Audit indépendant du code et des parcours

**Fait.** Examen des sources actuelles de Pécule 1.42.4 et rapport local dans `F:\Projets\livrables\audit-pecule-2026-11-04\rapport-audit.md`. Suite existante : 1 008 tests sur 1 008 réussis ; analyse Ruff F sans anomalie dans le code applicatif et trois imports inutilisés dans les tests. Reproductions isolées des défauts de fusion, validation, transfert et saisie ; 28 captures fictives créées, 10 examinées. Rafraîchissement mesuré autour de 3,8 secondes avec 10 000 opérations fictives. Aucun code applicatif ni donnée d’usage modifié.
**Pourquoi.** Repartir des sources et de preuves nouvelles pour prioriser la fiabilité des données, la conservation des saisies et la réactivité, sans utiliser les anciens audits comme preuves.
**Reste.** Choisir les corrections du rapport ; vérifier ensuite les parcours corrigés. Exécutable installé, installation, Linux, lecteur d’écran réel et pannes matérielles non testés. Aucune fabrication ni publication.

# Journal du projet Pécule

Carnet de bord des décisions et des étapes importantes.
La date la plus récente est en haut.

> Ce journal a été ouvert le **31 août 2026**. Il ne remplace pas le
> **journal de version** en tête de `comptesbudget/constants.py`, qui reste la
> référence de ce que chaque version publiée apporte : celui-ci raconte les
> séances de travail — ce qui a été fait, pourquoi, et ce qui reste ouvert —
> y compris quand elles ne donnent lieu à aucune version. Les entrées
> antérieures à cette date n'ont pas été reconstituées ; l'historique d'avant
> se lit dans `constants.py` et dans les messages de commit.
>
> **Ce journal est public** (il est dans le dépôt GitHub). Règle posée par
> André le 07-09-2026 et rappelée le 25-09-2026 : **aucun nom de personne,
> aucune adresse e-mail, aucun numéro de compte ou de carte, aucun montant
> réel** d'André, de ses proches ou des utilisateurs. Écrire « son épouse »,
> « le second compte », « un utilisateur du Crédit Agricole », et des montants
> inventés et ronds. Le détail réel va dans le journal du Bureau et la mémoire.
> Relire ce fichier avant chaque `git push`.

---

## 04-11-2026 — Recherche par champ et impression de la Recherche globale (1.42.6, installée)

**Fait.** Menu « Dans : Tout / Libellé / Note » à côté de la recherche, dans l'onglet Opérations et dans la Recherche globale ; règles communes dans le nouveau module `comptesbudget/recherche.py`. Bouton « 🖨 Imprimer… » dans la Recherche globale : même aperçu que la liste des opérations, avec enregistrement en PDF ; la feuille dit si le résultat dépasse les 500 lignes affichées. La ligne « Recherche » des feuilles imprimées précise le champ choisi. Notice et Lisez-moi à jour, version 1.42.6. 14 tests nouveaux, 1 040 tests sur 1 040 réussis ; écrans vus sur une base inventée.
**Pourquoi.** Demande d'un utilisateur : en cherchant une station-service dont le libellé contient un mot, il retrouvait aussi une opération dont la note contenait le même mot. Il voulait aussi imprimer le résultat d'une recherche. « Tout » reste le choix de départ : rien ne change pour qui ne s'en sert pas.
**Installée.** Contrôle de livraison sans défaut (seul « À VOIR » : la boîte « Échéances du mois » vue au démarrage par le pilote, comportement voulu depuis la 1.42.4). Exe construit sans le .bat, trois modules nouveaux retrouvés dans le PYZ, copie d'essai sur une base inventée : titre « Pécule — v1.42.6 », fermeture normale. Déployé dans le dossier d'usage : empreinte de `comptes.db` identique avant et après, ancien exe gardé en `Pecule.exe.avant-1.42.6`.
**Reste.** Prévenir l'utilisateur à la prochaine sortie publique. Vraie impression et vrai PDF pas essayés ; pas encore vue sur la vraie base.

## 04-11-2026 — Version 1.42.5 déployée sur le poste de développement

**Fait.** Corrections du contrôle des textes (commit `e763296`) mises dans la 1.42.5 (numéro, journal de version, Lisez-moi : commit `7607f4c`). Contrôle avant livraison : 1 026 tests sur 1 026, traduction de Qt présente, confidentialité et Ruff sans remarque ; le pilote à l'écran a ouvert 10 pages et 42 fenêtres, en clair et en sombre, et n'a vu que la boîte « Échéances du mois » attendue au démarrage depuis la 1.42.4. Corrections retrouvées dans les modules de l'exe ; titre « Pécule — v1.42.5 » lu sur une copie des données ; base de données inchangée (même empreinte avant et après).
**Pourquoi.** Profiter des corrections sans attendre la prochaine publication.
**Puis.** L'avant-dernière réserve d'exe (1.42.3) mise à la Corbeille ; la 1.42.4 reste seule.
**Reste.** Rien de publié.

## 04-11-2026 — Contrôle des textes affichés et de la traduction des boîtes

**Fait.** Contrôle sans modification, sur `main` (celui de la 1.42.4 installée). Traduction de Qt en ordre : 18 boutons standard et clic droit en français, aucun Oui / Non ni « Ne pas tenir compte », `qtbase_fr.qm` présent dans l'exe installé, installeur en français. 141 boîtes et fenêtres relevées, 1 285 textes d'écran lus un par un, notice et glossaire passés aux règles de la charte, 172 renvois de la notice confrontés aux boutons réels. Quinze écarts (X1 à X15) : titres de boîte trop vagues, « OK » dans cinq petites fenêtres de saisie, « Répondez oui » sans bouton Oui, « Revenir au sens », mois abrégés à l'anglaise (« Jun », « Jul »), « NON » en capitales, une apostrophe courbe, séparateur « • », jargon de la fusion et des sous-catégories, « casse », infobulle des Paramètres incomplète, types sans accent dans l'export CSV, « L'app » dans la notice, deux abréviations. Quatre choix (D1 à D4) et une anomalie vue en passant (A1, type « Chèque » en double possible dans le filtre).
**Pourquoi.** Même contrôle que pour les deux autres applis le même jour.
**Puis.** X1 à X15 corrigés, tests d'abord (`tests/test_textes_affiches.py`, 18 tests vus en échec) : titres de boîte précis ; nouvelles fonctions `demander_texte` et `demander_choix` (`ui/widgets.py`) dont le bouton dit l'action (« Créer », « Renommer », « Choisir »…) au lieu de « OK » ; « Choisissez « Reculer la date » » ; « Corriger le sens » et « entrée d'argent », type accentué dans ce message ; mois « Juin », « Juil », « Août », « Sept », « Mars » sur les axes et « Fin juin 2026 » dans l'infobulle ; « non » en minuscules ; apostrophe droite ; « · » comme séparateur ; fusion sans jargon ; « nom » d'une sous-catégorie ; « majuscules et minuscules » au lieu de « casse » ; infobulle des Paramètres complète ; types accentués dans l'export CSV ; notice sans « L'app », « KPI », « hebdo », « ex : ». Deux tests existants adaptés aux nouveaux mots. 1 026 tests sur 1 026, Ruff sans remarque ; axe des mois vu sur une image du Bilan (base d'essai) : rien ne se chevauche.
**Reste.** Pas encore dans un exe. Les choix D1 à D4 et l'anomalie A1 restent ouverts. Non couvert : l'allure des boîtes à l'écran, un Windows en anglais, la version Linux à l'écran.

## 03-11-2026 — Échéances du mois rappelées à l'ouverture

**Fait.** À la première ouverture du mois, s'il manque des échéances du Prévisionnel, Pécule le dit : « Vous avez 4 échéances pour novembre 2026 qui ne sont pas encore enregistrées », avec la liste. « Voir et créer… » affiche le Prévisionnel et ouvre l'assistant habituel ; « Plus tard » ne crée rien. Une seule fois par mois et par compte, jamais sans Prévisionnel, jamais en même temps que l'invitation « Votre avis ». Nouveau module `ui/echeances_ouverture.py`, réglage local `_meta_echeances_proposees_<compte>` (hors fusion). Notice complétée. 13 tests nouveaux ; 1 008 tests sur 1 008.
**Pourquoi.** Demande d'un utilisateur : ne plus avoir à penser au bouton « 📅 Générer les échéances du mois ». Il proposait un enregistrement automatique ; choix retenu : annoncer et faire créer d'un clic, car une échéance peut ne pas passer ce mois-ci ou arriver par l'import d'un relevé.
**Puis.** Version 1.42.4 (journal de version et Lisez-moi), boîte revue en thème sombre sur la même base d'essai, exe construit et déployé chez André.

## 03-11-2026 — Adresse de l'auteur des commits

**Fait.** Les commits pas encore publiés portent maintenant l'adresse anonyme que GitHub fournit à chaque compte, à la place d'une adresse personnelle. Réécriture limitée à ces commits et à l'adresse : contenu des fichiers, messages et dates inchangés (vérifié). Le contrôle de livraison vérifie désormais l'auteur des commits avant chaque sortie.
**Pourquoi.** Un audit a montré que l'adresse personnelle de l'auteur était lisible dans les commits publiés.
**Reste.** L'historique déjà publié n'est pas réécrit, pour ne pas casser les copies existantes et les versions publiées.

## 02-11-2026 — Import : garde-fou contre le relevé qui double les saisies

**Fait.** Nouveau module `garde_doublons.py`. Un fichier dont 5 opérations ou plus ressemblent à des saisies à la main (même montant, à quatre jours près) est annulé, puis le bouton Importer demande s'il faut l'importer quand même, Non par défaut. Sous ce seuil, le compte rendu signale les doublons possibles. 10 tests ajoutés, suite complète verte.
**Pourquoi.** Un relevé très long, importé sur un compte déjà saisi à la main, a créé des dizaines de doublons pointés et faussé le solde : dates et libellés diffèrent de ceux de la banque, l'anti-doublon ne pouvait pas les reconnaître. La question reste possible, car un utilisateur peut avoir de bonnes raisons d'importer.
**Puis.** 1.42.3 déployée sur le poste de développement. La notice disait les doublons toujours ignorés face à une saisie à la main : elle dit maintenant cette limite et ce que fait Pécule. Contrôle de livraison vert, garde-fou retrouvé dans l'exe installé, titre « Pécule — v1.42.3 » lu sur une copie des données, base de données inchangée (empreinte).
**Reste.** Rien de publié. Un doublon à plus de quatre jours d'écart n'est pas détecté.

## 02-11-2026 — Import : saisies prévues croisées entre elles (1.42.2)

**Fait.** `reserver_echeances_exactes` dans `csv_import.py` : avant de lire le relevé, chaque saisie prévue dont le montant exact y figure lui est réservée, et une autre ligne de même libellé ne peut plus la prendre. Le relevé OFX et le QIF passent par le même chemin. Deux tests ajoutés, 984 sur 984. Relevé réel rejoué sur une copie : catégories justes, base réelle inchangée.
**Pourquoi.** Trois virements du même émetteur, dont deux prévus : le relevé est lu ligne par ligne, et une ligne inattendue placée en tête a pris une prévue à son libellé. Les montants restaient justes, les catégories se sont croisées, sans alerte. Trouvé en alignant un classeur sur Pécule.
**Reste.** Version 1.42.2 déployée en local, non publiée, rien poussé. Le virement de compte à compte s'est bien rattaché des deux côtés sur un vrai relevé.

## 01-11-2026 — Premier virement réel saisi

**Fait.** Un virement saisi à l'usage dans la 1.42.1. La base a gagné exactement deux opérations, liées l'une à l'autre dans les deux sens, en échéances prévues non pointées, sur deux comptes différents. Intégrité de la base correcte, les autres opérations n'ont pas bougé en nombre.
**Pourquoi.** C'était le contrôle resté ouvert : le virement n'avait été essayé que dans les tests et sur des copies.
**Reste.** La suite du parcours n'est pas encore vue sur de vraies données : le rattachement des deux côtés à l'import du relevé.

## 01-11-2026 — Contour des cases en taille Grande (1.42.1)

**Fait.** En Grande et Très grande, le bord gauche des cases à cocher disparaissait selon leur position, ce qui se voyait surtout en mode sombre. Le contour est maintenant tracé au milieu des pixels. Test à 100, 115 et 130 %, dans les deux thèmes. Version 1.42.1 déployée en local, non publiée.
**Pourquoi.** Signalé à l'usage, sur « Voir les archives ». Avec un zoom non entier, le trait tombait à cheval sur deux pixels et Qt le coupait. Le test du 30-10 ne le voyait pas : il regardait la taille des fenêtres, pas le dessin des cases.
**Reste.** Les autres écrans restent à regarder en Grande et Très grande, en mode sombre.

## 01-11-2026 — Virement de compte à compte

**Fait.** Bouton « 🔁 Virement » dans Opérations, à partir de deux comptes : un formulaire crée la sortie et l'entrée, classées « Virements internes », marquées prévues et liées. Corriger la date ou le montant d'un côté corrige l'autre ; supprimer l'un supprime l'autre, et « Annuler » remet les deux. Un côté déjà pointé n'est jamais changé. Nouvelle colonne `virement_lie`, ajoutée seule à l'ouverture, reprise par l'export et la fusion. 976 tests sur 976, dont 18 nouveaux.
**Pourquoi.** Demandé par deux utilisateurs. Le lien évite de refaire deux fois une correction. Les opérations restent prévues pour que le relevé les complète sans doublon, et il ne se propage pas à l'import : chaque compte a son relevé, et la banque peut dater les deux côtés différemment.
**Suite.** Version 1.42.0 déployée en local, avec aussi les corrections de l'audit du 30-10, non publiée. Exe essayé sur une copie, puis installé : titre lu, opérations identiques à la copie d'avant, intégrité de la base vérifiée.
**Reste.** Essai à faire sur de vrais relevés. Prévenir les deux demandeurs à la sortie.

## 01-11-2026 — Corrections de l'audit du 30-10 reportées

**Fait.** Les deux lots de l'audit sont dans le code : une opération corrigée ne bloque plus l'import, l'archivage prévient avant de changer le solde comptable, la sauvegarde du jour est refaite après une reprise de données, les erreurs imprévues se disent et se notent dans `pecule-erreurs.log`, un seul seuil de budget (85 %), taille du texte réglable (Normale, Grande, Très grande). Titre du bandeau carte revu : « 170,00 € prévus le…, dont 120,00 € déjà annoncés par la banque », avec son test. 958 tests sur 958 sous Windows.
**Pourquoi.** Report décidé avant la sortie du 01-11. Le titre « à prélever » comptait aussi les achats non pointés, qui peuvent partir au prélèvement suivant.
**Reste.** Numéro de version, entrée du journal de version et exe : pas encore faits. Taille du texte à essayer après un vrai redémarrage. En Grande, la fenêtre dépasse 1 280 px : la notice le signale. Seuil de 85 % et nom « Déjà annoncé par la banque » validés.

## 01-11-2026 — Vidéo de présentation refaite

**Fait.** La vidéo du site et du README est refaite sur les vrais écrans de la
1.41.28, avec des données inventées : opérations, Bilan, Budget, Prévisionnel,
aperçu d'impression et mode sombre (1 min 09, même voix et même musique). Durée
corrigée dans le README et la page d'accueil, images d'aperçu refaites.
**Pourquoi.** L'ancienne vidéo montrait des écrans fabriqués, sans le bouton
« Imprimer… » ni le mode sombre. Le programme publié ne change pas : pas de
nouvelle version.
**Reste.** Rien pour le site.

## 01-11-2026 — Version 1.41.28 publiée

**Fait.** Contrôle de publication vert le jour même (926 tests sur 926, 10 pages
et 42 fenêtres ouvertes sans erreur), `main` poussé, release `v1.41.28` créée
avec l'installeur et le ZIP. Fichiers retéléchargés depuis les adresses publiques :
empreintes conformes ; release 1.23.0 inchangée ; site servi en 1.41.28 avec sa
vidéo. Installation Scoop essayée depuis le manifeste public, puis retirée.
Mise à jour Winget soumise (microsoft/winget-pkgs#467758).
**Pourquoi.** Sortie mensuelle prévue. L'exe publié date du 25-10 et ne contient
pas la préparation Linux du 29-10, invisible sous un Windows français : le numéro
reste 1.41.28 et l'étiquette `v1.41.28` est posée sur `39dbb25`, dont le code est
exactement celui de l'exe. `main` a quelques commits de plus, sans sortie Linux.
**Reste.** Suivre la demande Winget. Une copie du catalogue Scoop antérieure à la
réécriture de l'historique du dépôt ne se met plus à jour et reste sur 1.33.1 :
`scoop bucket rm pecule`, puis l'ajouter de nouveau, la répare. Reporter les
corrections de l'audit Linux, puis le virement de compte à compte.

## 29-10-2026 — Premier essai sous Linux : trois corrections

**Fait.** L'AppImage a été construite et essayée sur une machine Linux de
test (Ubuntu 24.04), pas encore dans WSL : 925 tests sur 925 sous Linux après
correction, fichier de 73 Mo, appli ouverte et manipulée (thème clair,
pictogrammes, compte et opération d'essai, bouton Mise à jour, base dans
`~/.local/share/Pecule`). Trois corrections reportées ici : montants et dates
imposés en français au démarrage (`imposer_format_francais`, un Linux en
anglais écrivait « 1,850.00 »), le test du bouton Mise à jour limité au
comportement Windows, le chemin complet de l'icône dans
`outils/construire_linux.sh`. Un test de plus ; 926 tests réussis sous Windows.
**Pourquoi.** Ce que l'essai a révélé ; la langue des montants était un vrai
défaut pour un utilisateur Linux, pas seulement un test.
**Reste.** Avant toute publication : publier le fichier sous le nom
`Pecule-x86_64.AppImage` (celui du bouton Mise à jour) ; construire sur une
Ubuntu plus ancienne pour viser Ubuntu 22.04, Debian 12 et Mint 21 (glibc
2.38 exigée sinon) ; signaler le paquet `libfuse2` pour le double-clic.
À essayer : WSL sur un vrai PC, un vrai bureau Linux (icône, menu), le
navigateur, l'import, l'impression, le thème sombre. À comparer sous Windows :
trait blanc du camembert quand il n'a qu'une catégorie.

## 29-10-2026 — Préparation de la version Linux

**Fait.** Le code de Pécule est prêt pour Linux, sans changement pour
Windows : sous Linux, les données vont dans `~/.local/share/Pecule`, les
messages d'erreur nomment correctement un fichier quelle que soit l'écriture
de son chemin, et le bouton « Mise à jour » propose l'AppImage au lieu de
l'installeur. Nouveau script `outils/construire_linux.sh`, qui construit une
AppImage dans WSL (tests, PyInstaller, appimagetool). 7 tests dans
`tests/test_linux.py` ; suite complète : 925 tests réussis sous Windows.
Commit local 5521503.
**Pourquoi.** André veut avoir la version Linux prête, sans la publier pour
l'instant. Pécule seul : c'est l'appli qui a d'autres utilisateurs.
**Reste.** Rien n'a encore tourné sous Linux : installer WSL (avec l'accord
d'André), lancer le script, essayer l'AppImage à l'écran. Ensuite seulement,
décider d'une publication (notes de version, page du site, README).

## 29-10-2026 — Site : lien vers la page d'accueil commune

**Fait.** Lien « Mes autres logiciels » ajouté en fin de pied de page des sept pages du
site (`docs/`), vers `https://andre12230-png.github.io/`, la page qui présente les trois
logiciels. Balises vérifiées sur les sept pages ; contrôle de publication : 918 tests sur
918, pilote à l'écran sans erreur, confidentialité sans rien de suspect.
**Pourquoi.** Relier le site de Pécule aux deux autres logiciels par une adresse unique.
**Reste.** Part avec la publication du 01-11 (rien poussé d'ici là). Le pied de page n'a pas
été regardé dans un navigateur.

## 27-10-2026 — Vidéo de présentation : nouvelle bande son

**Fait.** Bande son de `docs/media/pecule-presentation.mp4` remplacée : commentaire en français par une voix de synthèse (Rémy, edge-tts), une phrase par scène calée sur la légende affichée, et une musique rythmée composée par programme (aucun droit d'auteur), qui baisse quand la voix parle ; volume à −16 LUFS. Les images ne changent pas (identiques à l'ancienne vidéo, vérifié par empreinte), ni la durée (48 s), l'affiche ou le texte du site et du README. Essai sur le site servi en local : la nouvelle vidéo se charge et se lit. Commit local, rien poussé.

**Pourquoi.** Demande d'André, qui a choisi la voix parmi neuf. La première fin (« importer, ranger, prévoir » en mots isolés) était lue dans une autre langue : une voix multilingue devine la langue d'après le texte. Elle est réécrite en vraie phrase ; André a écouté et validé le résultat.

**Reste.** Partira avec la sortie du 01-11.

## 27-10-2026 — Vidéo de présentation sur le site et dans le README

**Fait.** Vidéo de présentation (48 s, 3,1 Mo, données d'exemple) ajoutée dans `docs/media/pecule-presentation.mp4` ; le site la lit en tête de la rubrique « Aperçu », avec une affiche tirée de son écran titre (`video-affiche.jpg`), sans lecture automatique. Le README affiche à la même place une image avec un bouton ▶ (`video-apercu.jpg`) qui ouvre la vidéo sur le site (`#video`). Essai sur le site servi en local : la vidéo se charge et se lit (1920×1080, 48 s). Contrôle de publication vert, 918 tests sur 918. Commit local, rien poussé.

**Pourquoi.** Demande d'André. GitHub ne lit pas dans un README une vidéo rangée dans le dépôt ; son lecteur intégré exige un envoi par le site github.com, qui publierait aussitôt, hors du rythme mensuel. L'image cliquable part avec le reste à la sortie.

**Reste.** Partira avec la sortie du 01-11. Contenu de la vidéo relu sur une image toutes les 3 secondes, pas image par image ; la bande son n'a pas été écoutée.

## 26-10-2026 — Lisez-moi.txt accentué

**Fait.** `Lisez-moi.txt`, livré dans l'archive et l'installeur, était écrit entièrement sans accents, avec « << >> » pour guillemets et « ... ». Il retrouve accents, « » et « … » ; le contenu ne change pas. La première ligne (« PECULE - version 1.41.28 ») garde sa forme : le contrôle de livraison y lit le numéro. Nouveau test `tests/test_lisez_moi.py`. Suite complète : 918 tests passés. Commit `301e34e`, rien poussé.
**Pourquoi.** Contrôle du français des trois applis du 26-10 : c'était l'écart le plus visible des textes livrés, à corriger avant la sortie du 01-11.
**Puis, avec l'accord d'André.** ZIP et installeur 1.41.28 refaits depuis le même `dist\Pecule` : le programme est identique au ZIP du 25-10, fichier par fichier (179 sur 179), seul `Lisez-moi.txt` change. Nouvelle empreinte du ZIP reportée dans `bucket/pecule.json` et le manifeste Winget 1.41.28 (commit `cffb5e4`). `Pecule-Setup.exe` et sa copie `Pecule-Setup-1.41.28.exe` remplacés ; les anciens fichiers sont gardés hors du dépôt. Contrôle de publication : **PRÊT, tout vert** (918 tests).
**Puis, installation d'essai** (demande d'André) : `Pecule-Setup.exe` en silence dans un dossier temporaire, sans raccourci de Bureau ; code 0. Les 180 fichiers du programme installé sont identiques à `dist\Pecule`, le Lisez-moi installé est celui du dépôt octet pour octet, et le Bloc-notes l'affiche avec ses accents (UTF-8). Menu Démarrer : « Pécule » et « Lisez-moi » ; version inscrite 1.41.28. Désinstallation silencieuse, code 0 : dossier, inscription de désinstallation et menu Démarrer retirés, aucun dossier de données créé ; la vraie base est inchangée (même empreinte avant et après).
**Reste.** Programme installé non lancé lors de l'essai (identique à celui essayé le 25-10). Publication le 01-11, après l'accord d'André.

## 25-10-2026 — 1.41.28 : la correction du bouton des règles entre dans la sortie du 01-11

**Fait.** Le contrôle de publication a bloqué sur la correction de la séance du 20-10 (7), restée non commitée. Le test a été rejoué contre l'ancien code (échec : la catégorie choisie à la main repassait dans celle de la règle), puis avec la correction (réussi). Numéro passé en 1.41.28 (`APP_VERSION`, journal de version de `constants.py`, en-tête et nouveautés de `Lisez-moi.txt`), puis le tout commité.
**Pourquoi.** Décision d'André : la correction part avec la publication, plutôt que d'attendre la sortie suivante. Elle protège les classements faits à la main, pour tous les utilisateurs.
Exe 1.41.28 construit et déployé chez André le même jour : contrôle de livraison passé, correctif retrouvé dans l'exe construit (et absent de l'ancien), base identique au déploiement (même empreinte), titre « Pécule — v1.41.28 ». Réserve `Pecule.exe.avant-1.41.28` à côté.
Réserve avant-1.41.27 mise à la Corbeille avec l'accord d'André ; avant-1.41.28 reste le filet.
Sortie préparée en local, à partir de l'exe déployé : ZIP `Pecule-1.41.28-win64.zip` (180 fichiers, archive conforme) et `Pecule-Setup.exe` dans `dist/`, empreinte du ZIP reportée dans Scoop et Winget, manifestes Winget et notes renommés de 1.41.23 en 1.41.28, « Version publiée » du README (avec Qonto, Imprimer…, échéance sautée et le bouton des règles), `softwareVersion` du site. Les notes de version reprennent tout depuis la 1.41.2, mode sombre et corrections de l'audit compris. Contrôle `--publication` : aucun bloquant, numéro à ses 7 emplacements, 915 tests sur 915, captures seules « à voir ».
Captures du site refaites sur le jeu inventé, regardées une à une (menu « Imprimer… », bouton « Sauter cette échéance », v1.41.28 ; les anciennes montraient encore « Rapport mensuel » et v1.41.22), puis validées par André. Contrôle `--publication --captures-verifiees` : PRÊT, tout est vert (915 tests sur 915).
Installeur 1.41.28 essayé sans rien laisser : installation silencieuse dans un dossier temporaire (sans raccourci au Bureau), appli ouverte sur une copie de la base (titre « v1.41.28 »), mise à jour par-dessus sur place, puis désinstallation ; ni programme, ni entrée « Applications », ni menu Démarrer restants ; base d'André et copie inchangées à chaque étape. Le dossier `%LOCALAPPDATA%\Pecule`, vide et présent avant l'essai (28-09), a ensuite été retiré à la demande d'André (`rmdir`, qui refuse un dossier non vide).
À la relecture, André a fait retirer l'import Qonto des notes de version puis du README : Qonto est une banque pour les professionnels, sans compte personnel. L'import reste dans l'appli, et le Lisez-moi (dans le ZIP et l'installeur) le cite encore, pour ne pas refaire l'archive. Contrôle `--publication --captures-verifiees` : PRÊT avant la retouche du README (915 tests), puis rapide après (sans tests, tout le reste vert).
Notes de version relues et validées par André le même jour.
**Reste.** Le 01-11, après accord d'André : push, release v1.41.28 avec `Pecule-1.41.28-win64.zip` et `Pecule-Setup.exe`, retéléchargement et comparaison des empreintes, puis soumission Winget. Si le code change d'ici là : nouveau numéro et tout refaire. En bas du Bilan, la sixième ligne des trois listes est coupée par le bord de la capture (défaut déjà présent avant, laissé tel quel). Le 01-11 : push, release v1.41.28 avec les deux fichiers, retéléchargement et comparaison des empreintes, puis soumission Winget. Fichiers de la sortie à refaire en 1.41.28 : README, site, Scoop, Winget, ZIP, installeur, notes de version. Captures du site à regarder.

## 20-10-2026 (7) — « Appliquer aux opérations existantes » ne remplace plus un classement

**Fait.** Le bouton « 🔄 Appliquer aux opérations existantes » de la fenêtre des règles (`rules_view.py`, `apply_all`) ne range plus que les opérations encore « Non classé » ; une opération déjà classée garde sa catégorie, et le message de fin dit combien ont été laissées telles quelles. Avant, il rejouait toutes les règles sur toute la base, sans question préalable, et remplaçait les catégories corrigées à la main (sauf règle « ne pas écraser »). Test d'abord (`tests/test_appliquer_regles_existantes.py`, en échec avant : la catégorie choisie à la main repassait dans celle de la règle) ; suite complète : 915 tests passés. Notice (section Règles auto) complétée.
**Pourquoi.** Des achats reclassés à la main dans une autre catégorie, pour que des avances remboursées s'annulent, seraient repartis dans la catégorie du marchand au premier appui. Décision d'André : « il ne faut pas écraser les modifications faites ». Pécule ne retient pas quelles catégories ont été choisies à la main ; marquer ces corrections aurait demandé une colonne de plus et n'aurait pas protégé celles déjà faites : on protège donc tout ce qui est déjà classé.
**Reste.** Conséquence voulue : changer la catégorie d'une règle ne reclasse plus l'historique déjà classé par ce bouton ; on passe par l'écran Catégories (« 🏷️ Recatégoriser toutes ces opérations… ») ou par Opérations, une à une. Pas encore dans un exe, ni dans le journal de version de `constants.py` (à écrire avec le prochain numéro), ni commité.

## 20-10-2026 (6) — 1.41.27 : import de l'export Qonto

**Fait.** `csv_import.py` reconnaît l'export des opérations de Qonto et le réécrit en relevé ordinaire avant l'import habituel (`releve_qonto_vers_csv`, comme pour le relevé LCL sans titres) : libellé pris dans « Nom de la contrepartie », date dans « Date de l'opération (local) », date de valeur dans « Date de la valeur (local) », montant dans « Montant total (TTC) » (ni TVA, ni Débit/Crédit, ni Solde), moyen de paiement en type, référence et note en informations. Titres français (export de l'appli) ou anglais (page d'aide de Qonto), séparateur point-virgule, virgule ou tabulation, dates avec heure, « année d'abord » ou à la française. Les catégories de trésorerie de Qonto ne sont pas reprises : les règles de Pécule classent. Test d'abord (`tests/test_import_qonto.py`, 9 cas, tous en échec avant avec le message « Aucune ligne de ce fichier ne nomme les colonnes ») ; suite complète : 914 tests passés. Essai sur un vrai export converti en CSV, dans une base jetable : toutes les lignes importées, somme des montants identique au fichier, aucun libellé vide, réimport sans doublon.
**Pourquoi.** Un export Qonto était refusé : aucune colonne « libellé », et des dates suivies d'une heure que Pécule ne lit pas. La date d'opération plutôt que la date de valeur : celle-ci est vide tant que l'opération est « En cours ». Choix d'André : les opérations « En cours » entrent non pointées ; au prochain import, devenues « Exécuté », elles sont reconnues comme doublons et pointées. Une opération refusée ou annulée n'est pas importée.
**Reste.** Non vérifiés sur le site de Qonto : le séparateur et le format des dates du CSV qu'il produit (d'où les variantes acceptées). Le fichier .xlsx n'est pas lu directement : il faut l'enregistrer en CSV. README à compléter à la publication. Essai complémentaire : un vrai CSV sorti directement de Qonto (point-virgule, UTF-8, dates « jj/mm/aaaa hh:mm ») s'importe sans retouche dans une base jetable, toutes lignes, même somme, réimport sans doublon. Notice et Lisez-moi complétés ; numéro passé en 1.41.27 pour l'exe déployé chez André. Exe 1.41.27 construit et déployé le même jour : contrôle de livraison passé (914 tests sur 914), correctif retrouvé dans l'exe installé, base identique au déploiement, titre « v1.41.27 ». Essai à l'écran dans un bac à sable (copie de l'exe, base et export Qonto inventés) : 3 opérations importées, celle « En cours » non pointée ; l'export suivant, où elle est « Exécuté », donne 3 doublons et la pointe. Windows Sandbox n'est pas activé sur le PC (non essayé). Réserve avant-1.41.26 mise à la Corbeille avec l'accord d'André ; avant-1.41.27 reste le filet.

## 20-10-2026 (5) — 1.41.26 : sauter une échéance « cette fois-ci »

**Fait.** Chaque récurrence retient ses dates sautées (colonne `sautees` de la table `recurring`, ajoutée sans toucher aux lignes existantes ; transportée par l'export JSON, tolérée absente dans un ancien export). `generate_occurrences` ne les produit plus : le bandeau du mois, le solde prévu, le prochain découvert, l'assistant « Générer les échéances » et le Prévisionnel cessent tous de les attendre. Deux façons de sauter : supprimer une échéance prévue ⏳ dans les Opérations pose la question (« Sauter cette fois-ci » / « Continuer de l'attendre », et « Annuler » rétablit aussi l'attente) ; dans le Prévisionnel, le bouton « ⏭ Sauter cette échéance » / « ↩ Rétablir cette échéance » agit sur la prévision choisie. Les prévisions montrent aussi les échéances du mois en retard et, en italique, celles qui sont sautées. Le bandeau du mois nomme désormais une échéance en retard, marquée « (en retard) ». Notice et Lisez-moi à jour ; la notice décrit aussi l'invitation de la séance (4). Tests d'abord (`tests/test_echeance_sautee.py`, 16 cas), échouant avant ; suite complète : 905 tests passés. Vérifié sur une copie de la vraie base (l'originale inchangée, même empreinte) : sorties à venir d'octobre ramenées au seul prélèvement restant, novembre toujours attendu ; aperçus des deux écrans relus.
**Pourquoi.** Une échéance mensuelle à montant variable n'avait rien prélevé ce mois-ci ; l'utilisateur avait supprimé sa ligne prévue, mais le Prévisionnel, ne voyant plus d'opération qui la couvre, la recomptait : le bandeau annonçait des sorties à venir trop fortes, et la ligne fautive, datée d'avant aujourd'hui, n'était nommée nulle part. Choix d'André : retenir le saut dans la base (plutôt qu'une ligne à 0 €). Une colonne plutôt qu'une table à part : même service, et la fusion JSON la transporte sans nouveau code.
**Reste.** Exe 1.41.26 construit et déployé chez André le même jour (correctif retrouvé dans l'exe, base identique au déploiement, titre « v1.41.26 », colonne ajoutée à l'ouverture, 42 récurrences intactes) ; la réserve précédente est à la Corbeille, avant-1.41.26 reste le filet. À André : sauter l'échéance du 15-10 dans le Prévisionnel. Partira avec la publication du 01-11.

## 20-10-2026 (4) — Relevé non reconnu : invitation à envoyer la forme du fichier

**Fait.** Quand un CSV ne donne aucune opération, la boîte « Import incomplet » se termine par une invitation : indiquer sa banque et recopier seulement la ligne des titres des colonnes, par « 💬 Votre avis », sans montant, libellé ni numéro de compte. Texte unique `INVITATION_FORMAT` (`csv_import.py`), ajouté dans `_import_files` (`ui/main_window.py`). Test d'abord (`tests/test_invitation_format_inconnu.py`, 3 cas : séparateur virgule, dates année d'abord, import réussi sans invitation), il échouait avant. Suite complète : 889 tests passés. Texte vérifié sur un fichier inventé.
**Pourquoi.** Décision de la séance (3) : attendre les retours des utilisateurs. Or un utilisateur dont l'import échoue écrit rarement ; l'invitation au bon moment augmente les chances d'un retour exploitable.
**Reste.** Pas d'exe construit : partira avec la prochaine version (nouveau numéro au prochain exe). Fait dans la même séance : la page d'aide « Mon relevé ne s'importe pas » (`docs/import-csv-problemes.html`, rubrique « Toujours bloqué ? ») demande aussi la ligne des titres et cite le bouton « Votre avis » ; vérifiée dans le navigateur. Elle sera en ligne à la publication du 01-11.

## 20-10-2026 (3) — Tester les CSV d'autres banques

**Fait.** Import CSV examiné en lecture seule et sources publiques consultées. Recommandations conservées dans `F:\Projets\livrables\pecule-csv-autres-banques-2026-10-20.md` : structures neutralisées, fichiers fictifs avec résultats attendus et essais chez des utilisateurs ; réglage des colonnes avec aperçu proposé. Quatre fichiers de tests ciblés lancés : 88 tests sur 88 réussis.
**Pourquoi.** Vérifier les différences de formats sans confondre un exemple inventé avec une preuve de compatibilité bancaire. Le séparateur point-virgule imposé et les dates ISO refusées restent les premières limites à traiter.
**Décision.** André choisit d'attendre les retours des utilisateurs volontaires (structure de leur CSV) plutôt que de développer le réglage des colonnes maintenant.
**Reste.** Rien d'engagé au-delà du chantier d'import déjà prévu après le 01-11 ; aucun code modifié, aucun relevé réel importé et aucune compatibilité bancaire nouvelle confirmée. Suite complète, interface et exécutable hors périmètre ; rien publié.

## 20-10-2026 (2) — OFX : « &amp; » traduit dans les libellés

**Fait.** Les codes de caractères de l'OFX (« &amp; », « &lt; », « &gt; », « &quot; », « &#201; »…) sont traduits dans tous les champs lus (`champ()`, `ofx_import.py`). Un libellé « GAMMA &amp; CO » arrive maintenant en « GAMMA & CO ». Quatre tests ajoutés dans `tests/test_ofx_import.py` ; ils échouaient avant la correction. Suite complète : 886 tests passés.
**Pourquoi.** Trou trouvé en confrontant le guide de validation au code : aucun test ne contenait de caractère spécial OFX. Seuls les codes complets, terminés par « ; », sont traduits, pour qu'un « & » laissé nu par la banque reste intact. Réimporter un ancien relevé ne crée pas de doublon : l'opération est reconnue par son FITID, pas par son libellé (un test le prouve). Les libellés déjà importés avec « &amp; » restent tels quels dans la base.
**Reste.** Dates AAAA-MM-JJ et séparateurs virgule ou tabulation en CSV, à traiter après le 01-11. Pas d'exe construit : la correction partira avec la prochaine version.

## 20-10-2026 — Plan de validation des imports

**Fait.** Guide de validation lu et comparé aux imports, tests et documentation locaux. Proposition conservée dans `F:\Projets\livrables\pecule-plan-validation-imports-2026-10-20.md` : réutiliser les moteurs et le bilan existants, compléter les fichiers fictifs et les tests, puis préparer le suivi des compatibilités et les vérifications sur GitHub.
**Pourquoi.** Adapter le guide à ce qui existe déjà ; distinguer la preuve par test fictif d'un essai bancaire réel documenté.
**Reste.** Proposition à décider, aucun développement engagé. Aucun test exécuté, aucun import réel ni compatibilité nouvelle confirmée. Rien publié.

## 19-10-2026 (4) — Version 1.41.25 installée chez l'auteur

**Fait.** Numéro 1.41.25 (les trois impressions de « 🖨 Imprimer… »). Contrôle de livraison : 882 tests sur 882, confidentialité et ruff sans remarque. Exe construit (version lue dans le fichier : 1.41.25) ; présence du module d'impression vérifiée dans l'archive de l'exe. Essayé sur une base inventée en mode sombre : titre « v1.41.25 », les trois aperçus s'ouvrent et restent clairs. Installé : base de l'auteur identique avant et après (empreinte SHA-256), 177 fichiers sur 177 dans `_internal`. Ancienne version gardée en réserve sous le suffixe `.avant-1.41.25` (exe, `_internal`, Lisez-moi), à côté de la réserve `.avant-1.41.24`.
**Pourquoi.** L'auteur essaie les impressions chez lui avant la sortie du 01-11.
**Reste.** Essai par l'auteur, sur ses comptes et sur une vraie imprimante. La réserve `.avant-1.41.24` (la 1.41.23) a été rangée le même jour, avec l'accord de l'auteur, dans le dossier de quarantaine du ménage ; il ne reste que `.avant-1.41.25`. Livrables de la sortie à refaire en 1.41.25.

## 19-10-2026 (3) — Imprimer : le Bilan avec ses graphiques

**Fait.** Troisième choix de « 🖨 Imprimer… » : « 🏠 Bilan avec graphiques ». Une copie du Bilan, pour la période choisie en haut, est construite hors écran en couleurs claires (le thème de l'écran est remis aussitôt, même en cas d'erreur), puis photographiée bloc par bloc : tuiles, bandeaux du mois et de la carte, alerte budget, les deux graphiques, la courbe du solde, les trois listes. Un bloc par image : une page ne coupe jamais un graphique. Le tour des blocs est blanc (pas le crème de la fenêtre) et le détail des bandeaux, lu au survol à l'écran, est écrit en entier. Les rappels propres à l'écran (sauvegarde, solde de départ, opérations antérieures) sont laissés de côté. 3 tests ajoutés (`test_impression_bilan.py`), dont un en mode sombre ; suite complète : 882 tests sur 882. PDF regardés sur une base inventée : un mois passé en sombre et le mois en cours en clair, une page chacun.
**Pourquoi.** Dernière des trois impressions demandées par les utilisateurs pour la sortie du 01-11. Photographier le vrai Bilan évite d'en écrire une seconde version pour le papier, qui finirait par différer de l'écran.
**Reste.** Pas essayé sur une vraie imprimante ni en noir et blanc : les graphiques reposent sur des couleurs (barres vertes et rouges, camembert), les légendes nomment chaque série. Textes des tuiles assez petits une fois réduits à la page (environ 6 points). Aucun exe construit.

## 19-10-2026 (2) — Imprimer : liste des opérations et rapport du mois

**Fait.** Le bouton « 🖨 Rapport mensuel » du menu de gauche devient « 🖨 Imprimer… », qui propose « 📄 Rapport du mois » et « 📋 Opérations affichées ». La seconde imprime la liste de l'onglet Opérations telle qu'elle est affichée (période du haut : mois, année ou toute la période ; filtres Pointage, catégorie, type, sens, recherche ; même ordre), avec un aperçu, l'impression et l'enregistrement en PDF. La feuille rappelle en haut la période et les filtres, répète la ligne de titres à chaque page, garde le signe « - » et la coche ✔ (lisible en noir et blanc), et donne en bas le total des débits, des crédits et le mouvement. Nouveau module `ui/impression.py` : la fenêtre d'aperçu y est commune au rapport du mois. Notice mise à jour. 7 tests ajoutés (`test_impression_operations.py`) ; suite complète : 879 tests sur 879. Contrôle à l'œil sur une base inventée : un mois (1 page), une année (130 lignes, 4 pages), les non pointées (1 page).
**Pourquoi.** Un utilisateur demandait d'imprimer par année, par mois ou seulement les opérations non pointées. L'écran Opérations sait déjà faire ces choix : imprimer ce qu'il montre évite un second jeu de critères à apprendre.
**Reste.** L'impression du Bilan avec ses graphiques, prévue elle aussi avant le 01-11 (faite ensuite, entrée (3)). La colonne « Solde » dans le tableau des opérations, demandée par le même utilisateur, est remise à plus tard : un solde ligne à ligne n'est juste que trié par date et sans filtre, il faudra choisir quoi afficher dans les autres cas. Aucun exe construit : le numéro de version changera au prochain déploiement.

## 19-10-2026 — Impression avancée avant la sortie de novembre

**Fait.** L’impression du rapport mensuel, de la liste des opérations et du Bilan avec graphiques est désormais prévue avant la sortie du 01-11-2026. Feuille de route et suivi Notion actualisés ; tâche ajoutée dans F:\Projets\TASKS.md. Aucun code modifié.
**Pourquoi.** Nouvelle échéance demandée : elle remplace la décision de reporter ce chantier à début décembre. Développement déjà en cours dans Claude Code, selon la précision reçue ; suivi uniquement dans cette séance.
**Reste.** Réaliser l’accès « Imprimer… », le choix du contenu et l’aperçu ; vérifier les trois impressions sur fond blanc, y compris en mode sombre et en noir et blanc, avant de refaire les livrables.

## 19-10-2026 — Présentation du site précisée

**Fait.** Titre de page, résumés de partage, description structurée et introduction
reprécisés autour des comptes personnels et du budget. Une explication pratique
sur le budget a été ajoutée. Les guides d'import et leurs adresses sont conservés.
Au total, 71 contrôles automatisés ont réussi sur les trois pages : liens et
ressources, données structurées, adresse canonique, validations Google, suivi
GoatCounter et autres métadonnées. Six captures ont été examinées, soit l'en-tête
et la section pratique de chaque site à 1281 px de large.
**Pourquoi.** Rendre plus explicite le besoin auquel répond le logiciel et aider
à préparer un budget à partir des fonctions déjà présentes.
**Reste.** Changements locaux, à intégrer à une prochaine sortie après accord.
La vérification visuelle n'a pas couvert l'affichage mobile ; aucun test de
l'application ni aucune publication SEO n'ont été faits.

## 19-10-2026 — Proposition de référencement sur JeTelecharge

**Fait.** Présentation de la version publique préparée dans le formulaire de
JeTelecharge, puis envoyée par l'auteur. La page de confirmation a été lue :
la proposition est enregistrée. Aucun changement du programme ni nouvelle
version publiée pendant cette démarche.
**Pourquoi.** Essayer un relais supplémentaire pour faire connaître le logiciel.
**Reste.** Acceptation et mise en ligne à confirmer ; ne pas envoyer de doublon.
Les mesures de visites ne permettent pas de compter les installations ou les
utilisateurs actifs.

## 18-10-2026 — 1.41.24 : phrase de la recherche globale accordée

**Fait.** La Notice disait « Recherche dans tout l'historique, toute la période
confondues » : un pluriel accroché à un singulier, laissé par le remplacement de
« toutes périodes » du 08-10. Test d'abord (`test_toute_la_periode_sans_faute_d_accord`,
en échec sur la phrase), puis « quelle que soit la période choisie ». Suite
complète : 871 tests sur 871. Contrôle de livraison vert (deux « À VOIR »
acceptés : ce journal non commité, l'entrée de la 1.41.24 pas encore écrite).
Exe construit avec un PATH limité à Python et Windows, aucune DLL système
embarquée ; phrase corrigée retrouvée dans le module extrait de l'exe ; essai
sur une base fictive : titre « Pécule — v1.41.24 », fermeture propre.
Installée chez l'auteur : base identique avant et après (empreinte), réserve
« avant-1.41.24 » (exe, `_internal`, Lisez-moi).
**Pourquoi.** Trouvé par l'audit des fichiers du 18-10 ; la faute était dans la
1.41.23 prévue pour la sortie du 01-11.
**Reste.** La sortie du 01-11 portera la 1.41.24 : ZIP, installeur, fiches Scoop
et Winget, notes, README et site, préparés en 1.41.23, sont à refaire. Pécule
n'a pas été ouvert sur la vraie base : à l'auteur de lire « v1.41.24 » dans le
titre. Deux réserves présentes (avant-1.41.23, avant-1.41.24) : une de trop.

## 17-10-2026 — Actualité de l’audit vérifiée

**Complément.** À la demande de l’auteur, PDF actualisé et daté du 17 octobre :
version 1.41.23, 870 tests, nouveautés depuis l’analyse et distinction entre
la vérification du jour et les captures du 16 octobre. Trois pages contrôlées
en texte et en image ; original du 16 octobre conservé sur le Bureau.

**Fait.** Comparaison du PDF d’analyse du 16 octobre avec les sources locales
1.41.23 et l’historique : les deux défauts restent présents (menu rogné quand
la barre de défilement apparaît, conseil inadapté dans une base entièrement
vide). Les cinq recommandations restent pertinentes ; les écrans concernés
n’ont pas changé depuis la 1.41.22 examinée. Suite complète relancée :
870 tests sur 870 réussis en 73,79 s. Les trois pages du PDF ont été relues.
**Pourquoi.** Le rapport reste valable sur le fond, mais il mentionne encore
la 1.41.22 et 854 tests. La 1.41.23 ajoute le choix du thème au premier
lancement et la lecture des relevés LCL sans titres ; elle ne corrige pas
les constats de cet audit.
**Reste.** Aucune correction du programme engagée et
aucun nouvel essai visuel de l’application : les 21 captures de l’audit
n’ont pas été refaites. Exécutable installé, grossissement Windows,
lecteur d’écran, gros historique et incidents disque non revérifiés.
L’impression élargie reste prévue après la sortie de novembre.

## 16-10-2026 (5) — Version 1.41.23 installée

**Fait.** Pécule était fermé. Ancien programme (1.41.22) mis en réserve : `Pecule.exe.avant-1.41.23`, `_internal.avant-1.41.23`, `Lisez-moi.txt.avant-1.41.23`. Exe, `_internal` (robocopy /MIR) et Lisez-moi de la 1.41.23 copiés. Base : même empreinte SHA-256 avant et après. Fichiers installés identiques un à un à ceux essayés sur dossier jetable (exe et 177 fichiers de `_internal`) ; numéro 1.41.23 lu dans l'exe. Contrôle en mode publication : tout est vert, sauf les captures, qui restent à regarder.
**Pourquoi.** Demande de l'auteur : la version publiée doit être la dernière essayée chez lui.
**Reste.** Pécule n'a pas été ouvert sur la vraie base : à l'auteur de le lancer. Réserve avant-1.41.22 (exe, `_internal`, Lisez-moi) mise à la Corbeille le même jour avec l'accord de l'auteur ; avant-1.41.23 reste seule ; base vérifiée identique après. Captures, puis `--captures-verifiees`.

## 16-10-2026 (4) — Sortie 1.41.23 préparée

**Fait.** Numéro porté à 1.41.23 (constants, Lisez-moi, README, site) ; notes de version et manifestes Winget renommés de 1.41.22 en 1.41.23 et complétés des deux nouveautés (question Clair / Sombre au premier lancement, relevés CSV LCL sans titres). Exe construit sans le .bat ; les deux nouveautés vérifiées dans le programme compilé. Archive `Pecule-1.41.23-win64.zip` (180 fichiers, conforme) et installeur `Pecule-Setup.exe` (copie `Pecule-Setup-1.41.23.exe`) dans `dist/`. Empreinte reportée dans Scoop et Winget ; validation Winget locale réussie. Contrôle de livraison : 870 tests sur 870, aucune DLL parasite, confidentialité sans alerte. L'exe démarre sur un dossier jetable, titre v1.41.23 ; il ne repose pas la question à un utilisateur qui a déjà choisi son thème. Ligne « Version publiée » du README remise au format attendu par le contrôle. Commits locaux `ca479d3`, `bd53a2b`, `b46b5a3`, `0703bc1`.
**Pourquoi.** Décision de l'auteur : la sortie du 01-11 portera la question Clair / Sombre ; la 1.41.22 préparée n'est jamais sortie.
**Reste.** Installer la 1.41.23 chez l'auteur avant la sortie (le contrôle en mode publication l'exige). Captures du site : l'écran principal n'a pas changé, les regarder puis relancer le contrôle avec `--captures-verifiees`. Page « Mon relevé ne s'importe pas » du site à compléter pour LCL. Installeur réel non essayé. Rien publié ni poussé.

## 16-10-2026 (3) — Relevé CSV sans ligne de titres

**Fait.** Un utilisateur de LCL (version 1.41.2) a envoyé un relevé « T_cpte_<guichet>_<compte>_du_…_au_….csv » refusé avec « Aucune ligne de ce fichier ne nomme les colonnes ». Ce fichier n'a pas de titres et suit un ordre fixe : date, montant, type, compte, libellé de débit, libellé de crédit, code, catégorie ; la première et la dernière ligne donnent le solde du compte. Nouvelle fonction `releve_sans_entete_vers_csv` (`csv_import.py`) : quand aucune ligne de titres n'est trouvée et que CHAQUE ligne a cette forme, le fichier est réécrit en mémoire avec ses titres (comme le QIF) ; lignes de solde écartées, libellé pris dans l'une ou l'autre colonne, « Alimentation:Epicerie » découpé en catégorie et sous-catégorie. Test d'abord (7 tests, données inventées), suite complète : 870 tests réussis. Essai sur une copie du vrai fichier dans une base jetable : toutes les opérations lues, les deux soldes écartés, réimport sans doublon. Commit local `508332f`.
**Pourquoi.** Ce format ne pouvait pas être corrigé simplement par l'utilisateur : ajouter une ligne de titres aurait importé les deux soldes comme des opérations et perdu les libellés des rentrées.
**Reste.** Pas dans la 1.41.22 préparée : il entrera dans la 1.41.23 avec la question Clair / Sombre. Les deux soldes du fichier ne concordent pas avec la somme de ses opérations (achats carte à débit différé ?) : Pécule ne s'en sert pas. Mettre à jour la page « Mon relevé ne s'importe pas » du site à la prochaine sortie.

## 16-10-2026 (2) — Clair ou Sombre demandé au tout premier lancement

**Fait.** Nouveau module `comptesbudget/premier_theme.py` : au premier lancement, après le verrou et avant la sauvegarde du jour et la fenêtre, une petite boîte demande « Clair » ou « Sombre » (Clair par défaut) et rappelle Paramètres › Apparence. Le choix est enregistré avec la vérification habituelle et s'applique tout de suite. Posée seulement à un nouvel utilisateur : aucun thème choisi et pas encore de `comptes.db`. Notice complétée. 9 tests ajoutés ; suite complète : 863 tests réussis. Essai à l'écran sur une base vide et des préférences jetables : question, Sombre, accueil et fenêtre en sombre, Paramètres coché sur Sombre, question non reposée. Commit local `5245858`.
**Pourquoi.** Demande de l'auteur, la même dans les trois applications : le mode sombre était caché dans Paramètres, où un nouvel utilisateur ne le cherche pas.
**Reste.** La 1.41.22 préparée pour la sortie du 01-11 ne contient pas ce changement : pour l'inclure, passer en 1.41.23 (journal de version de `constants.py` compris) et refaire ZIP, installeur et fiches Scoop/Winget, dont l'empreinte change. Installeur réel non essayé.

## 16-10-2026 — Analyse critique de Pécule

**Suivi Notion.** Les pages des idées et des priorités ont été actualisées : deux défauts confirmés, cinq améliorations proposées, résultats des 854 tests et des 21 captures, référence au PDF du Bureau. Cinq modifications ciblées relues dans les deux pages ; historique et autres projets conservés, corrections non engagées, impression maintenue après la sortie de novembre.

**Complément.** Analyse complète mise en PDF de trois pages, contrôlée en texte et en image, puis déposée sur le Bureau.

**Fait.** Analyse de la version locale 1.41.22, sans correction du programme
ni lecture des données d'usage. Les 854 tests recensés ont réussi (72,75 s).
Vingt et une captures natives sur données fictives : cinq onglets en janvier
et juillet en clair, cinq en juillet en sombre, saisie dans les deux thèmes
et quatre vues sans données, à 1280 × 689 pour la fenêtre principale.
Deux défauts constatés : le menu est rogné de 14 px à droite quand sa barre
verticale apparaît ; le graphique des dépenses conseille de changer de
période même si toute la base est vide. Le Bilan mélange un solde du jour
et des indicateurs de la période, et reste dense sur petite fenêtre.
Un exemple fictif confirme que « Virements internes » affecte le taux
d'épargne, contrairement à « Épargne » ; ce choix doit être clarifié.
**Pourquoi.** Distinguer les défauts reproduits des préférences visuelles et
des évolutions possibles, avant de décider d'une nouvelle série de travaux.
Les protections des imports, suppressions et sauvegardes, les états vides
et les deux thèmes constituent des points forts à conserver.
**Reste.** Choisir les corrections et améliorations : menu, guidage vide,
hiérarchie du Bilan, sens des analyses et des dates, aide à la saisie.
L'impression élargie reste déjà prévue après la sortie de novembre.
Pas d'essai avec lecteur d'écran, grossissement Windows, gros historique,
incident disque réel ni installeur ; aucun essai sur les données d'usage.

## 15-10-2026 (6) — Impression : demande des utilisateurs, prévue après la sortie

**Fait.** Rien dans le code. Constat : seul le rapport mensuel s'imprime, et
il faut ouvrir « 🖨 Rapport mensuel » puis « Imprimer… » pour le trouver.
Plan retenu : une entrée « 🖨 Imprimer… » au menu de gauche, qui demande quoi
imprimer — le rapport du mois, les opérations affichées, le Bilan avec ses
graphiques — puis montre un aperçu. En couleur sur fond blanc, même en mode
sombre ; rien qui repose sur la couleur seule (signe « - », noms et
pourcentages écrits) pour les imprimantes noir et blanc.
**Pourquoi.** Plusieurs utilisateurs ont demandé comment imprimer ; ils
veulent pouvoir imprimer les trois. Décision d'André : après la sortie du
01-11, pour ne pas refaire une version déjà construite et vérifiée.
**Reste.** Tout est à faire, après le 01-11, pour une publication début
décembre. Les opérations et le Bilan n'ont aucune impression aujourd'hui.

## 15-10-2026 (5) — Version 1.41.22 préparée pour la sortie

**Fait.** Correction du libellé du graphique « Évolution sur 12 mois » : le
nom du mois et l’astérisque restent visibles. Le contrôle de livraison a
réussi sur **853 tests sur 853**. Les captures fictives du Bilan ont été
vérifiées en clair et sombre en janvier et juillet ; quatre captures
promotionnelles ont été refaites avec le jeu de démonstration. Le ZIP et
l’installeur 1.41.22 ont été construits ; le dossier autonome contient 180
fichiers. Les manifestes Scoop et Winget 1.41.22 sont préparés localement.
Un test supplémentaire de cohérence des manifestes a d'abord échoué sur
l'empreinte Winget, puis réussi après correction : l'empreinte est bien celle
du ZIP, comme dans Scoop. La version 1.41.22 est installée localement ; le
programme précédent et ses bibliothèques sont conservés. Le fichier de
comptes a exactement la même empreinte avant et après la mise à jour.
La première fabrication a échoué au démarrage : des bibliothèques Windows
provenant d'un autre outil avaient été collectées depuis PATH. La version
précédente a été rétablie, puis le programme reconstruit avec un PATH limité
à Python et Windows. Le nouvel exécutable a été ouvert avec succès sur une
base fictive avant son installation. Le contrôle de livraison partagé
détecte désormais ces DLL ; ses 37 tests passent.
**Pourquoi.** Préparer la sortie prévue sans publier les artefacts ni soumettre
les manifestes avant la date choisie.
**Reste.** Publier le 1er novembre, puis soumettre les manifestes Winget et
mettre à jour Scoop. Les liens des nouveaux manifestes ne seront disponibles
qu'une fois l'archive publiée.

## 15-10-2026 (4) — Mode sombre et complétion relus dans l’interface

**Fait.** La copie de la version 1.41.21 a été ouverte sur une base d’essai
contenant trois opérations fictives. Le Bilan et le formulaire de saisie ont
été regardés en mode sombre. Dans la catégorie, « alim » propose
« alimENTATION » ; la touche Tab complète le champ en « ALIMENTATION ».
Le formulaire a été annulé et la fenêtre fermée sans enregistrer : la base
contient toujours ses trois opérations. À 1282 × 832, le nom du dernier mois
de l’axe du graphique « Évolution sur 12 mois » est tronqué (« O… »), alors
que le graphique du solde affiche « Oct ».
**Pourquoi.** Vérifier dans l’application empaquetée le cas de complétion qui
n’était pas couvert par les essais clavier automatisés, et relire le mode
sombre sur des données fictives.
**Reste.** Défaut de libellé tronqué du graphique à examiner. `py -m pytest`
n’a pas pu démarrer : aucun Python installé n’est enregistré auprès du
lanceur. Les 852 tests réussis sont le dernier chiffre du contrôle précédent,
pas une vérification de cette séance. Pour la sortie du 01-11, mettre à jour
le README et le site (encore en 1.41.2), Scoop (1.41.2) et préparer la mise à
jour Winget (1.23.0).

## 15-10-2026 (3) — Version 1.41.21 installée : reprise par copie vérifiée

**Fait.** Numéro 1.41.21 à ses trois endroits (commit `5d12602`). Contrôle de
livraison vert (852 tests sur 852 ; notice, Lisez-moi et README relus : ils
disent « copié, l'original n'est pas touché », toujours vrai). Exe construit
sans le .bat ; la correction est dans l'exe (`_verifier_copie`,
`_effacer_sans_erreur` et `.reprise.tmp` trouvés dans le module compilé). Titre
« v1.41.21 » lu sur une base d'essai, puis dans l'installation ; `comptes.db`
identique avant et après la copie (SHA-256). Réserve `Pecule.exe.avant-1.41.21`.
**Pourquoi.** Demande de l'auteur : installer la correction sans attendre la
sortie du 01-11.
`Pecule.exe.avant-1.41.20` (l'exe 1.41.19) à la Corbeille avec l'accord de
l'auteur ; `Pecule.exe.avant-1.41.21` seule réserve.
**Reste.** Sortie du 01-11.

## 15-10-2026 (2) — Reprise d'un fichier : copie vérifiée avant de remplacer la base

**Fait.** « Reprendre mes données » copie l'ancien `comptes.db` dans
`comptes.db.reprise.tmp`, à côté de la base, le vérifie (intégrité SQLite,
tables de Pécule, même nombre d'opérations que l'original), puis le met en
place d'un seul coup (`os.replace`). En cas d'échec, le temporaire est effacé et
la base vide reste intacte. `_verifier_base_pecule` ferme maintenant sa
connexion : `with sqlite3.connect(...)` ne la fermait pas, et le temporaire
resté ouvert ne pouvait plus être déplacé sous Windows (vu pendant la
correction : le test de la reprise normale restait bloqué). Deux tests écrits
d'abord (copie interrompue, copie tronquée sans erreur), en échec avant :
l'appli plantait même sur « database disk image is malformed ». 852 tests sur
852, aucune remarque ruff ajoutée. Commit local `5744198`.
**Pourquoi.** Point ouvert de l'audit du 13-10 : une copie interrompue laissait
une base à moitié écrite alors que le message disait « Rien n'a été modifié ».
**Reste.** Pas d'exe construit (1.41.21 sur demande) ; partira avec la sortie
du 01-11.

## 15-10-2026 — Installeur : même contrôle complet que l'archive

**Fait.** `outils/faire_installeur.py` ne cherchait qu'un fichier de comptes au premier niveau de `dist/Pecule` ; il appelle désormais `verifier_contenu`, comme `faire_archive.py` : rien d'autre que le programme, à toutes les profondeurs. Tests d'abord (4 cas d'intrus faisaient aller l'installeur jusqu'à la compilation), 850 tests sur 850. Le vrai `dist/Pecule` passe le contrôle. Pas de nouvel exe : l'application ne change pas.
**Pourquoi.** Même angle mort trouvé ce jour dans les deux autres applis ; un relevé oublié dans un sous-dossier serait parti dans l'installeur, alors que l'archive l'aurait refusé.
**Reste.** Rien pour ce point.

## 14-10-2026 (18) — Version 1.41.20 : contre-vérification d'A02 corrigée

**Fait.** « 1_000 » est refusé, et surtout la fusion convertit elle-même
chaque montant admis en nombre avant de l'écrire (opérations, récurrences,
règles, comptes) : le contrôle et la base ne lisent plus les nombres
différemment. Tests d'abord (« 1_000 » échouait), 845 tests sur 845.
Version 1.41.20 construite et installée ; réserve avant-1.41.19 à la
Corbeille avec l'accord d'André, avant-1.41.20 gardée.

**Pourquoi.** Trou trouvé par la contre-vérification (entrée 17).

**Reste.** README à la sortie du 01-11.

## 14-10-2026 (17) — Vérification du complément de validation JSON

**Fait.** Code au commit 67d9818 contrôlé ; 840 tests sur 840 réussissent en
65,21 secondes. Le montant texte « invalide » est désormais refusé avant
écriture. Un essai supplémentaire sur base fictive montre que « 1_000 »
est encore accepté par le contrôle, enregistré comme texte par SQLite,
puis fait échouer le calcul des revenus et dépenses. Preuve conservée dans
le suivi local de l’audit ; rapport actualisé.

**Pourquoi.** La conversion de texte en nombre utilisée pour vérifier un
montant accepte plus de formats que la conversion faite au stockage.

**Reste.** Convertir les montants admis en nombres avant enregistrement, ou
refuser les formats incompatibles. Aucun code applicatif ni donnée d’usage
modifié par cette vérification ; aucun exécutable construit ou déployé.

## 14-10-2026 (16) — A02 fermé : les valeurs d'un export sont vérifiées

**Fait.** La fusion d'un export JSON vérifie maintenant, avant toute
écriture, les montants et les dates de chaque enregistrement : opérations,
récurrences, règles, comptes, budgets et réglages de départ. Un montant
« invalide », vide, vrai/faux, infini, écrit avec une virgule, ou une date
impossible, fait refuser le fichier avec un message qui nomme l'opération
et la valeur fautive ; la base n'est pas touchée. Un nombre écrit en texte
(« -12.5 », anciens exports) reste accepté et rangé comme nombre. 28 tests
ajoutés (`tests/test_audit_suivi_a02.py`) ; 840 tests sur 840 réussissent.
Un export tiré d'une copie de la base réelle passe le nouveau contrôle.

**Pourquoi.** Dernier point ouvert de la vérification de l'audit : la
structure était contrôlée, pas les valeurs, et un montant texte cassait
ensuite le calcul des revenus et des dépenses.

**Reste.** Pas de nouvelle version construite ni déployée. Les champs de
texte et les cases (pointée, active…) ne sont pas contrôlés : SQLite les
range sans casser les calculs. README à actualiser à la publication.

## 14-10-2026 (15) — Vérification indépendante des corrections d’audit

**Fait.** Comparaison du code de la version 1.41.19 avec celui de l’audit
initial. 812 tests sur 812 réussissent en 67,35 secondes. Huit points sont
entièrement corrigés. La fusion JSON est atomique, mais un montant de type
texte reste accepté puis fait échouer le calcul des revenus et dépenses,
comme le montre une reproduction sur base fictive.

A09 est retiré : la superposition des graphiques venait de la méthode de
capture de l’audit. Les essais avec la boucle normale de Qt, sur le code
initial comme sur le code actuel, restent propres après cinq et treize
changements de période. Rapport, note d’interface et PDF rectifiés ; les
versions initiales sont conservées dans le dossier de suivi local.

**Pourquoi.** Distinguer les corrections vérifiées d’un artefact de contrôle
et compléter la validation des données de fusion au-delà de leur structure.

**Reste.** Tester puis refuser les montants invalides avant fusion. Le README
reste à actualiser lors de la publication. Aucun code applicatif ni donnée
d’usage modifié pendant cette vérification ; l’exécutable installé n’a pas
été contrôlé de nouveau.

## 14-10-2026 (14) — Audit, lot 4 : l'affichage (v1.41.19) ; audit terminé

**Fait.**
- A10 : le texte d'exemple de la recherche (onglet Opérations) mesurait
  275 px avec la vraie police pour un champ de 260 : il était coupé. Il
  devient « Libellé, montant (45,30), date… » (189 px), et le détail, avec
  le renvoi à « Rechercher » (Ctrl+F), passe dans une infobulle. Tests écrits
  d'abord (`tests/test_audit_lot4_affichage.py`) ; comme les tests tournent
  sans les polices de Windows, ils bornent le nombre de caractères, la
  largeur en pixels ayant été mesurée et regardée à part.
- A09 (axes du Bilan superposés après plusieurs changements de période) :
  **non reproduit dans l'appli réelle, donc pas de correction.** Reproduit
  d'abord avec un script qui fait tourner Qt par à-coups (processEvents),
  comme l'audit : axes ET listes du bas superposés. Mais avec la vraie
  boucle d'événements de Qt (app.exec), celle de l'appli, le Bilan reste
  propre après 5 changements espacés de 300 ms, et après 13 changements
  espacés de 60 ms (animations en cours). Les éléments remplacés ne sont
  détruits que par la boucle d'événements : un script qui ne la fait pas
  tourner les garde à l'écran. À revoir seulement si l'auteur ou un
  utilisateur le voit dans l'appli.
Numéro 1.41.19. 812 tests sur 812, ruff propre. Installée chez l'auteur :
contrôle passé, correction prouvée dans l'exe, base identique (SHA-256),
titre « v1.41.19 » lu depuis le dossier d'usage ; réserve
Pecule.exe.avant-1.41.19 ; la réserve avant-1.41.18 à la Corbeille, avec
son accord. La réserve avant-1.41.17 à la Corbeille, avec son accord.
**Pourquoi.** Dernier lot de l'audit du 14-10-2026.
**Reste.** Audit terminé : les dix constats sont traités (neuf corrigés, A09
non reproduit), ainsi que R01 et R02 ; R03 (README à 1.41.2) se règle à la
sortie du 01-11-2026.

## 14-10-2026 (13) — Audit, lot 3 : les calculs (v1.41.18)

**Fait.** Deux constats de l'audit (10), vérifiés sur le code et reproduits
par des tests qui échouaient (`tests/test_audit_lot3_calculs.py`, 9 cas,
gardés ; les trois tests d'écran échouent bien sur l'ancien Bilan) :
- A04 : le Budget déduisait un remboursement de la catégorie de l'achat, le
  Bilan et le rapport le comptaient comme un revenu (exemple inventé :
  81,8 % d'épargne affichés au lieu de 90 %). Règle unique désormais
  (`utils.revenus_et_depenses_nets`) : sur la période, chaque catégorie fait
  son total ; négatif, dépense nette ; positif, revenu net. Le mouvement total
  ne change jamais, et des apports plus forts que les dépenses de leur
  catégorie restent des revenus pour l'excédent. Appliquée au taux d'épargne,
  au camembert, aux listes « Dépenses par catégorie » et « Sources de
  revenus », au graphique des douze mois et au rapport mensuel. La tuile
  « Mouvement » garde les entrées et sorties brutes du relevé.
- A05 : l'alerte de découvert partait de demain ; une échéance due ce jour ou
  une opération du jour pas encore passée en banque y échappait. Elle part
  d'aujourd'hui ; ce qui est déjà pointé à ce jour n'est pas recompté.
Notice et Glossaire complétés. Effet mesuré, en lecture seule, sur les
données de l'auteur : un seul mois change, de quelques points.
Numéro 1.41.18. 810 tests sur 810, ruff propre. Installée chez l'auteur :
contrôle passé, corrections prouvées dans l'exe, base identique (SHA-256),
titre « v1.41.18 » lu depuis le dossier d'usage ; réserve
Pecule.exe.avant-1.41.18 (et avant-1.41.17, à la Corbeille si l'auteur le
veut). La réserve avant-1.41.16 à la Corbeille, avec son accord.
**Pourquoi.** Audit du 14-10-2026, troisième lot choisi par l'auteur.
**Reste.** Lot 4 (affichage : A09 axes du Bilan, A10 texte de recherche coupé).

## 14-10-2026 (12) — Audit, lot 2 : les imports (v1.41.17)

**Fait.** Deux constats de l'audit (10), vérifiés sur le code et reproduits
par des tests qui échouaient (`tests/test_audit_lot2_imports.py`, 10 cas,
gardés) :
- A03 : l'import cherchait les doublons parmi les opérations visibles ; une
  opération archivée n'était pas reconnue, sa recréation échouait sur son
  identifiant et tout le relevé était annulé, nouvelles lignes comprises.
  Nouvelle méthode `list_tx_avec_archives()` pour l'import (archives du compte
  importé seulement). Vaut aussi pour l'OFX et le QIF, qui passent par l'import
  CSV.
- A06 : une année sur deux chiffres recevait toujours « 2000 + » (05/09/99 →
  2099). Même convention que le QIF désormais : 00 à 69 → 2000 et plus, 70 à
  99 → 1900 et plus ; un test garde l'accord des deux.
Numéro 1.41.17. 801 tests sur 801, ruff propre. Installée chez l'auteur :
contrôle passé, correction prouvée dans l'exe, base identique (SHA-256), titre
« v1.41.17 » lu depuis le dossier d'usage ; réserve Pecule.exe.avant-1.41.17
(et avant-1.41.16, à la Corbeille si l'auteur le veut). La réserve
avant-1.41.15 à la Corbeille, avec son accord.
**Pourquoi.** Audit du 14-10-2026, deuxième lot choisi par l'auteur.
**Reste.** Lots 3 (calculs : A04, A05) et 4 (affichage : A09, A10).

## 14-10-2026 (11) — Audit, lot 1 : protéger les fichiers (v1.41.16)

**Fait.** Les cinq points « protection » de l'audit (10), chacun vérifié sur
le code puis reproduit par un test qui échouait, corrigés, tests gardés
(`tests/test_audit_lot1_protection.py`, 25 cas) :
- A01 : les trois exports (CSV des opérations, export JSON, PDF du rapport)
  refusent le fichier de comptes et tout fichier .db, et ajoutent leur
  extension (`comptesbudget/destinations.py`). L'export CSV écrasait
  réellement la base d'essai.
- A02 : la fusion vérifie tout le fichier avant d'écrire (`verifier_export` ;
  les exports de toutes les versions restent acceptés) et se fait en tout ou
  rien (`db.batch()`). Avant, une fusion ratée laissait une opération que la
  première écriture suivante rendait définitive. Trois tests de `test_sync.py`
  portent désormais la marque de tout vrai export.
- R02 : un export JSON qui échoue le dit en clair.
- A07 : `Construire-Exe.bat` s'arrête au lieu d'effacer une comptes.db trouvée
  dans dist\.
- A08 et R01 : `outils/faire_archive.py` n'ouvre ni n'efface plus aucune base
  (il s'arrête), et refuse tout fichier qui n'est pas du programme (trois
  fichiers nommés à la racine, .dll .pyd .qm .zip .ico dans _internal),
  dans le dossier comme dans le .zip. Vérifié sur la vraie appli construite :
  180 fichiers, aucun refusé.
Notice : une fusion refuse un fichier abîmé sans rien modifier.
Numéro 1.41.16. 791 tests sur 791, ruff propre. Installée chez l'auteur :
contrôle passé, corrections prouvées dans l'exe, base identique (SHA-256),
titre « v1.41.16 » lu depuis le dossier d'usage ; réserve
Pecule.exe.avant-1.41.16 (et avant-1.41.15, à la Corbeille si l'auteur le
veut).
**Pourquoi.** Audit du 14-10-2026 ; l'auteur a choisi de corriger par lots,
la protection des données d'abord.
**Reste.** Lots 2 (imports : A03, A06), 3 (calculs : A04, A05) et 4
(affichage : A09, A10).

## 14-10-2026 (10) — Audit de la protection des données et des calculs

**Fait.** Audit du code, de la suite de tests, de l’interface et des outils de
fabrication de la version locale 1.41.15. Les 766 tests recensés réussissent
après reprise d’un test gêné par les droits du dossier temporaire. Des essais
sur données fictives ont reproduit des défauts d’export CSV, de fusion JSON,
de réimport après archivage, de remboursements, d’échéance du jour et de dates
anciennes, ainsi que des risques dans la fabrication des livrables.
La relecture de 71 captures couvre les cinq onglets, deux tailles, deux
périodes et deux thèmes ; elle reproduit une superposition des axes du Bilan
après plusieurs rafraîchissements et un texte d’exemple de recherche coupé.
Le rapport complet a été converti en PDF : huit pages relues, dix constats
présents et deux preuves visuelles. La copie déposée sur le Bureau a été
contrôlée comme identique au PDF vérifié.

**Pourquoi.** Les tests existants ne couvraient pas ces scénarios. Protéger les
fichiers de comptes et rendre les fusions entièrement annulables en cas
d’erreur sont les priorités avant les corrections de calcul.

**Reste.** Aucune correction applicative, aucune publication ni modification
des données d’usage. Rapport et reproductions conservés dans le dossier
d’audit local. L’exécutable installé et les livrables réels n’ont pas été
reconstruits ni contrôlés dans cette séance.

## 14-10-2026 (9) — Mode sombre, relecture et version 1.41.15

**Fait.** Les deux points de la relecture. Pastilles des catégories : en
sombre, quatre passaient sous 3 pour 1 sur le fond des tableaux
(« Impôts et taxes » 1,2, « Banque et assurances » 1,4, « Logement -
maison » 1,9, « Loisirs » 2,9) ; `couleur_categorie()` les éclaircit en
gardant leur teinte, jusqu'à 3 pour 1, pour les écrans seulement (le
rapport mensuel garde `cat_color()`). Encadrés de la Notice : Qt ne
dessinait pas leur trait de gauche ; ils deviennent des tableaux d'une
case avec un vrai cadre, dans les deux thèmes. Tests écrits d'abord.
Notice mise à jour : elle disait « Pécule s'affiche toujours en clair »,
elle explique désormais Paramètres › Apparence. Numéro monté à 1.41.15
pour l'installer chez l'auteur et juger le mode sombre sur ses données.
766 tests sur 766.
**Pourquoi.** Mode sombre promis pour la sortie du 01-11-2026 ; l'auteur
veut l'essayer avant.
Installée chez l'auteur : contrôle passé, nouveautés prouvées dans
l'exe, base identique (SHA-256), titre « v1.41.15 » lu depuis le
dossier d'usage ; réserve Pecule.exe.avant-1.41.15 ; la réserve
avant-1.41.14 à la Corbeille, avec son accord.
**Reste.** Son avis sur le mode sombre, à l'usage.

## 14-10-2026 (8) — Mode sombre, fin de l'étape 2 : Votre avis, Mise à jour, rapport mensuel

**Fait.** « Votre avis » et « Mise à jour » prennent leurs couleurs dans
le thème. Défaut trouvé en image : en sombre, l'aperçu du rapport mensuel
écrivait son texte en blanc cassé sur son fond ivoire, illisible (son
HTML ne fixe pas la couleur du texte, qui venait du thème). Test écrit
d'abord (il échouait), gardé ; l'aperçu reçoit désormais les couleurs du
clair, quel que soit le thème. Le PDF produit en sombre a été rendu en
image : noir sur blanc, conforme. Nouveau test : aucun fichier d'écran,
hors rapport mensuel, n'écrit de couleur en dur. 761 tests sur 761.
Étape 2 terminée : tous les écrans suivent le thème.
**Pourquoi.** Mode sombre promis pour le 01-11-2026.
**Reste.** Étape 3 : relecture de chaque écran en sombre, avec deux
points déjà notés (pastilles de catégories foncées peu visibles ;
encadré « astuce » de la Notice peu détaché), puis une version installée
chez l'auteur pour juger. Contrôle de livraison à lancer avant l'exe.

## 14-10-2026 (7) — Mode sombre, étape 2 : la Notice et le Glossaire

**Fait.** La feuille de style de la Notice et du Glossaire n'est plus
écrite en dur dans leur texte : `style_notice()` et `style_glossaire()`
la construisent à partir du thème au moment de l'affichage (texte,
titres, encadrés « astuce » et « attention », tableaux, touches et code).
Le texte de la Notice ne change pas. Tests : la Notice rejoint la liste
des écrans sans couleur en dur ; son texte se lit sur chacun de ses fonds
dans les deux thèmes ; Notice et Glossaire construits en sombre. 756
tests sur 756. Début de la Notice, Glossaire, un tableau et les deux
sortes d'encadrés regardés en image, en sombre et en clair.
**Pourquoi.** Suite du mode sombre promis pour le 01-11-2026.
**Reste.** « Votre avis » et « Mise à jour ». À la relecture : en
sombre, l'encadré « astuce » se détache moins de la page qu'en clair
(Qt ne dessine pas le trait de gauche, seul le fond le distingue) ; les
pastilles foncées des catégories.

## 14-10-2026 (6) — Mode sombre, étape 2 : les assistants

**Fait.** Les cinq assistants d'`assistants.py` (harmoniser les
catégories, doublons, pré-remplir le prévisionnel, générer les échéances
du mois, harmoniser les libellés) prennent leurs couleurs dans le thème.
Ils rejoignent la liste des écrans sans couleur en dur. 752 tests sur
752. Les cinq regardés en image, en sombre et en clair, sur des données
inventées : tout se lit.
**Pourquoi.** Suite du mode sombre promis pour le 01-11-2026.
**Reste.** Notice, « Votre avis », « Mise à jour ». À la relecture
(étape 3) : les pastilles des catégories aux couleurs foncées
(« Banque et assurances », « Logement - maison », « Impôts et taxes »)
se voient mal sur le fond sombre ; décider s'il leur faut une variante
plus claire en sombre.

## 14-10-2026 (5) — Mode sombre, étape 2 : les fenêtres de saisie

**Fait.** Les fenêtres de `dialogs.py` (saisie d'une opération,
reclassement, Paramètres, Mes comptes, archives, règle, opération
récurrente, catégories proposées) prennent leurs couleurs dans le thème.
Défaut trouvé en image : le calendrier des cases de date écrivait
samedis et dimanches dans le rouge vif de Qt, 3,7 pour 1 sur le fond
sombre et 4,0 sur le blanc, sous les 4,5 de la charte. Test écrit
d'abord (il échouait), gardé ; les sept cases de date passent par
`calendrier_lisible`, qui met les week-ends au rouge des dépenses du
thème (en clair aussi, un rouge un peu plus foncé qu'avant). 750 tests
sur 750. Six fenêtres et le calendrier regardés en image, en sombre et
en clair, sur des données inventées.
**Pourquoi.** Suite du mode sombre promis pour le 01-11-2026.
**Reste.** Assistants, Notice, « Votre avis », « Mise à jour », rapport
mensuel (qui restera clair). Puis l'étape 3 : relecture et version
installée chez l'auteur.

## 14-10-2026 (4) — Mode sombre, étape 2 : le Bilan et ses graphiques

**Fait.** Le Bilan prend toutes ses couleurs dans le thème : tuiles,
cartes et leur en-tête, bandeau du mois (vert ou rouge), Encours carte,
bandeaux orange, alerte budget, listes du bas, infobulles. Les trois
graphiques aussi : étiquettes des axes, traits, grille et légendes
suivent le thème (laissés à QtCharts, ils restaient gris moyen, prévus
pour un fond clair). Le chiffre écrit sur une barre « Dépenses » passe au
noir en sombre, où cette barre est un rouge clair. Tests : le Bilan
rejoint la liste des écrans sans couleur en dur ; chiffres des barres
lisibles dans les deux thèmes ; Bilan construit en sombre (cartes, axes,
légendes). 748 tests sur 748. Bilan regardé en entier en image, en sombre
et en clair (animations coupées pour la capture), sur une base inventée.
**Pourquoi.** Suite du mode sombre promis pour le 01-11-2026 ; le Bilan
est l'onglet qui s'ouvre au démarrage.
**Reste.** Fenêtres de saisie (`dialogs.py`), assistants, Notice,
« Votre avis », « Mise à jour », rapport mensuel (qui restera clair).
Pastilles et camembert gardent les couleurs des catégories dans les deux
thèmes : à juger à la relecture. Puis l'étape 3.

## 14-10-2026 (3) — Mode sombre, étape 2 : le menu et les tableaux

**Fait.** Le menu de gauche et tous les tableaux (Opérations, Budget,
Catégories, Prévisionnel, Règles auto, Sous-catégories, Tous les comptes,
Rechercher) prennent leurs couleurs dans le thème : plus aucune couleur
écrite en dur dans ces dix fichiers. Les barres du Budget ont leurs
couleurs propres en sombre : barres plus foncées (vert, orange, rouge)
sous un chiffre clair, sur une piste plus sombre que la ligne ; en clair,
rien ne change. Nouveau test `tests/test_theme_sombre_ecrans.py` : aucune
couleur en dur dans les écrans convertis (liste qui s'allongera), barres
du Budget lisibles dans les deux thèmes, tableau des opérations et menu
construits en sombre. 744 tests sur 744. Quatre onglets regardés en image,
en sombre et en clair, sur une base inventée.
**Pourquoi.** Suite du mode sombre promis pour la sortie du 01-11-2026 ;
on commence par ce qu'on voit le plus.
**Reste.** Bilan et ses graphiques, fenêtres de saisie (`dialogs.py`),
assistants, Notice, « Votre avis », « Mise à jour ». Les couleurs des
catégories (pastilles) restent les mêmes dans les deux thèmes : à
regarder à la relecture. Puis l'étape 3 (relecture de chaque écran).

## 14-10-2026 (2) — Mode sombre, étape 1 : les deux palettes et le réglage

**Fait.** Inventaire des couleurs de l'interface : environ 110 couleurs
écrites en dur dans 19 fichiers, sans endroit central. Nouveau module
`comptesbudget/theme.py` : toutes les couleurs rangées par rôle
(« fond_page », « debit », « alerte_fond »…), en clair et en sombre, avec
les valeurs de la charte commune aux trois applis ; `T` est rempli sur
place par `choisir_theme()`, si bien qu'un module qui l'a importé voit
toujours le thème de la session. `app.py` : palette Qt construite depuis le
thème (`palette_pour`), reliefs de Fusion posés en sombre (Light, Mid,
Dark…, sinon traits clairs), contour des cases lu au moment de dessiner,
thème lu en tout premier dans `main()`. ⚙️ Paramètres : partie
« Apparence », Clair / Sombre, pour tous les comptes, au prochain
démarrage ; un changement de thème compte comme une saisie à protéger ;
changer le seul thème ne redemande pas le solde de départ. Le choix est
gardé dans les préférences de Windows (`QSettings`, clé
`apparence/theme`), jamais dans `comptes.db`. Tests :
`tests/test_theme_sombre.py` (contrastes des deux palettes, réglage,
palette Qt, fenêtre Paramètres) ; `conftest.py` redirige les préférences
vers un fichier temporaire et remet le clair après chaque test. 730 tests
sur 730. Fenêtre Paramètres regardée en image dans les deux thèmes.
**Pourquoi.** Mode sombre promis à un utilisateur pour la sortie du
01-11-2026. Le thème doit être connu avant d'ouvrir la base (les premières
boîtes de message s'affichent avant), d'où les préférences de Windows ; ce
n'est pas une donnée des comptes, et la base ne change pas de structure.
**Reste.** Étape 2 : remplacer les couleurs écrites en dur par `T[...]`,
écran par écran (menu, tableaux, fenêtres, assistants, Bilan et ses
graphiques, Notice), puis faire lire au test de relecture des couleurs les
deux palettes. Le rapport mensuel (PDF, impression) doit rester clair.
Étape 3 : relecture en image de chaque écran en sombre. Rien à livrer avant.

## 14-10-2026 — Textes Winget publiés, tout ce qui est en ligne vérifié

**Fait.** `winget show` trouve le paquet et `winget download` vérifie l'empreinte de l'archive 1.23.0 ; `winget install` n'a pas pu être essayé sur un poste où Pécule est déjà inscrit dans une version plus récente (non forcé). Les deux commits Winget ont été publiés seuls, depuis une branche partie d'`origin/main`, sans les commits des versions 1.41.3 et suivantes. Relus ensuite en ligne : page d'accueil du site, README, `winget/README.md`, ce journal, page de confidentialité (identique au dépôt), fiche du catalogue Winget, release v1.23.0 (archive et empreinte intactes), manifeste Scoop (1.41.2, empreinte conforme à la release), questionnaire « Votre avis » (ouvert, 11 questions, « winget » parmi les modes d'installation, aucune nouvelle réponse).
**Pourquoi.** Annoncer Winget sans attendre la sortie du 1er novembre, et s'assurer que chaque porte d'entrée d'un nouvel utilisateur mène au bon fichier.
**Reste.** Avec la sortie du 1er novembre : remonter les manifestes de `winget/` et `bucket/pecule.json`, soumettre la nouvelle version à Winget. Le site n'a pas de page propre à Scoop : il ne mentionne Scoop nulle part.

## 13-10-2026 — Pécule accepté dans Winget

**Fait.** La demande microsoft/winget-pkgs#416272 (version 1.23.0) a été approuvée et fusionnée le 13 octobre, trois jours après la dérogation à la politique 1.8. Le README, la page d'accueil du site et `winget/README.md` donnent désormais `winget install --id andre12230-png.Pecule` et `winget upgrade`. Ces textes sont publiés seuls le 14 octobre, avant la sortie du 1er novembre.
**Pourquoi.** Offrir une installation en une commande ; le paquet était la dernière voie d'installation encore « en attente ».
**Reste.** Le 14 octobre, le catalogue connaît le paquet et `winget download` vérifie l'empreinte de l'archive. Remonter les manifestes de `winget/` et soumettre la nouvelle version avec la sortie du 1er novembre ; d'ici là, ne pas toucher au `.zip` de la 1.23.0.

## 13-10-2026 — Une catégorie tapée garde ses majuscules et minuscules (v1.41.14)

**Fait.** Les cases Catégorie et Sous-catégorie des quatre fenêtres de
saisie (opération, reclassement de plusieurs lignes, règle, opération
récurrente) gardent désormais le nom tapé tel quel. Avant, taper
« Alimentation » puis Entrée redonnait « ALIMENTATION » si ce nom était
déjà dans la liste : Qt cherche les noms connus sans tenir compte de la
casse et remplaçait la frappe. Nouvelle fonction `garder_la_frappe`
(`ui/dialogs.py`) : elle retient la dernière frappe et la remet si Qt la
remplace par le même mot écrit autrement. Un début de mot complété par la
case (« alim » → « ALIMENTATION ») n'est pas touché. Test écrit d'abord
(il échouait), gardé : `tests/test_categorie_garde_la_casse.py`, 9 cas ;
711 tests passent.
**Pourquoi.** Signalé par un utilisateur : après un import QIF, des
catégories en capitales ne pouvaient plus être réécrites, même supprimées
puis retapées. Astuce donnée en attendant : reclasser en cliquant
« Enregistrer » sans appuyer sur Entrée.
Installée chez l'auteur à sa demande : numéro monté à 1.41.14, contrôle
passé (711 tests ; Notice relue, déjà juste : « ou tapez-en une
nouvelle »), exe construit et installé, base identique ; réserve
Pecule.exe.avant-1.41.14 ; la réserve avant-1.41.13 à la Corbeille, avec
son accord.
**Reste.** La complétion d'un début de mot n'est pas couverte par le test
(sans écran, Qt ne complète pas). Publication avec la sortie du 01-11-2026.

---


## 11-10-2026 (7) — Une phrase par onglet, au survol (v1.41.13)

**Fait.** Chaque onglet (Bilan, Opérations, Budget, Catégories,
Prévisionnel) a une infobulle qui dit ce qu'il contient, dans les mots
de la Notice (§ 3). C'est l'équivalent des sous-titres de page des deux
autres applis, sans titre en tête qui prendrait de la hauteur. Un test
le garde ; 702 tests passent ; une infobulle regardée en image.
**Pourquoi.** Demande de l'auteur : harmoniser les sous-titres des pages.
Pécule n'en avait pas ; entre l'infobulle d'onglet et un titre de page,
il a choisi l'infobulle.
Numéro monté à 1.41.13 ; contrôle passé (702 tests), exe construit,
installé (base identique, titre « v1.41.13 » lu depuis le dossier
d'usage) ; réserve Pecule.exe.avant-1.41.13.
Réserve Pecule.exe.avant-1.41.12 (la 1.41.11) mise à la Corbeille, avec
l'accord de l'auteur.
**Reste.** Rien.

## 11-10-2026 (6) — Infobulles du menu de gauche (v1.41.12)

**Fait.** « Nouvelle opération » a son infobulle (avec son raccourci,
Insert, dans l'onglet Opérations) ; « Mise à jour » a les mêmes mots que
dans les deux autres applis (« … rien n'est vérifié automatiquement »).
Un test exige une infobulle sur chaque bouton du menu ; 701 tests passent.
**Pourquoi.** Demande de l'auteur : harmoniser les infobulles des trois bandeaux.
Numéro monté à 1.41.12 ; contrôle passé (701 tests), exe construit,
installé dans le dossier d'usage (base identique, titre « v1.41.12 » lu
depuis le dossier d'usage) ; réserve Pecule.exe.avant-1.41.12.
Réserve Pecule.exe.avant-1.41.11 (la 1.41.10) mise à la Corbeille, avec
l'accord de l'auteur.
**Reste.** Rien.

## 11-10-2026 (5) — Marges du menu de gauche gardées par un test

**Fait.** Rien ne change à l'écran : Pécule avait déjà 6 px en haut et 4
en bas, la valeur retenue pour les trois applis. Le test de la version en
pied vérifie désormais ces deux marges ; 700 tests passent.
**Pourquoi.** Demande de l'auteur : harmoniser la marge du bas des trois
bandeaux ; 4 px est celle de Pécule, dont le menu ne peut pas grandir
(687 px sur ~689).
**Reste.** Rien.

## 11-10-2026 (4) — Nom de l'appli en tête du menu de gauche (v1.41.11)

**Fait.** « Pécule » ouvre le menu de gauche, en bleu nuit gras (9,18 pour 1
sur le crème), comme le nom des deux autres applis. Le menu montait alors à
705 px, au-delà des ~689 utiles d'un portable 1366 × 768 : marge du haut
ramenée à 6 px, 4 px entre le nom et « Saisie », 8 px (au lieu de 11) avant
les autres titres. Mesuré vraies polices : 684 px. Bandeau regardé en image ;
un test garde le nom ; 700 tests passent.
Puis, à la demande de l'auteur, le sous-titre « Vos comptes et votre
budget » sous le nom (les mots du site, le modèle de Recharges VE). Pour
tenir : 6 px avant les titres, 4 px de marge en bas, version sans espace
au-dessus. Mesuré : 687 px, 2 px de marge seulement. Image regardée ;
700 tests passent.
**Pourquoi.** Demande de l'auteur : harmoniser le nom de l'appli dans le
bandeau, puis lui donner un sous-titre comme les deux autres applis.
Numéro monté à 1.41.11 ; exe construit, installé dans le dossier d'usage
(base identique avant et après, titre « v1.41.11 » lu depuis le dossier
d'usage) ; réserve Pecule.exe.avant-1.41.11.
Réserve Pecule.exe.avant-1.41.10 (la 1.41.9) mise à la Corbeille, avec
l'accord de l'auteur.
**Reste.** Sur une installation vide, le bouton « Reprendre un fichier » s'ajoute et le menu
défile sur un portable (c'était déjà le cas avant).

## 11-10-2026 (3) — Version en pied du menu de gauche (v1.41.10)

**Fait.** Le numéro de version (« v1.41.9 ») s'affiche en bas du menu de
gauche, en petit et en gris (#5A5A5A, 5,65 pour 1 sur le crème), comme dans
le Photovoltaïque et Recharges VE. Il reste aussi dans le titre de la fenêtre.
Un test le garde ; 699 tests passent ; bandeau regardé en image.
**Pourquoi.** Demande de l'auteur : harmoniser la version affichée dans le
bandeau avec les deux autres applis.
Puis la Notice (§ 9) dit où lire son numéro : en bas du menu et dans le
titre. Numéro monté à 1.41.10 ; exe construit, installé dans le dossier
d'usage (base identique avant et après, titre « v1.41.10 » lu depuis le
dossier d'usage) ; réserve Pecule.exe.avant-1.41.10.
Réserve Pecule.exe.avant-1.41.9 (la 1.41.8) mise à la Corbeille, avec
l'accord de l'auteur.
**Reste.** Rien.

## 11-10-2026 (2) — Menu de gauche à 212 px, comme les deux autres applis (v1.41.9)

**Fait.** Le menu de gauche passe de 184 à 212 px de large. Mesuré, vraies
polices, sur une copie d'une base réelle : largeur minimale de la fenêtre
1 174 px (1 146 avant, +28), toujours fixée par l'onglet Prévisionnel ; il
reste 106 px sous les 1 280 d'une moitié d'écran. Capture à 1 280 px
regardée : libellés entiers, rien ne déborde. Un test garde les 212 px ;
698 tests passent.
**Pourquoi.** Demande de l'auteur : harmoniser la largeur du bandeau avec le
Photovoltaïque et Recharges VE.
Puis numéro monté à 1.41.9 ; exe construit, installé dans le dossier
d'usage (base identique avant et après, titre « v1.41.9 » lu depuis le
dossier d'usage) ; réserve Pecule.exe.avant-1.41.9.
Réserve Pecule.exe.avant-1.41.8 (la 1.41.7) mise à la Corbeille, avec
l'accord de l'auteur.
**Reste.** Rien.

## 11-10-2026 — Ménage du menu de gauche, installée chez l'auteur (v1.41.8)

**Fait.** Plus de section « Mettre au propre » : son titre redisait son seul
bouton. « 🧹 Mettre au propre… » passe dans « Mes données », après la
Sauvegarde externe. Dans son sous-menu, « Nettoyer catégories » prend 🧽 au
lieu de 🧹, l'emoji du bouton qui l'ouvre. Le tableau « Outils du menu de
gauche » de la Notice suit désormais l'ordre de l'écran. Côté code : le bouton
à menu n'a plus de clic vide (`lambda: None`), commentaires recomptés.
Trois tests ajoutés (ordre complet du menu, sous-menu sans l'emoji de son
bouton, Notice dans l'ordre du menu) ; 697 tests passent.
**Pourquoi.** Demande de l'auteur : faire le ménage dans le bandeau de gauche
des trois applis.
Numéro monté à 1.41.8. Exe construit, installé dans le dossier d'usage
(base identique avant et après, titre « v1.41.8 » lu depuis le dossier
d'usage) ; réserve Pecule.exe.avant-1.41.8.
Réserve Pecule.exe.avant-1.41.7 (la 1.41.6) mise à la Corbeille, avec
l'accord de l'auteur.
**Reste.** Rien.

## 10-10-2026 — Plus grosses dépenses : un libellé par ligne

**Fait.** Dans le Bilan, la liste « Plus grosses dépenses » réunit sur une seule ligne les dépenses de même libellé de la période (majuscules et espaces en bout de texte mis à part), avec leur total ; la ligne dit « 2 fois » à la place de la date. Même chose dans le rapport mensuel imprimable. Nouvelle fonction `plus_grosses_depenses` dans `utils.py`, 5 tests (`test_plus_grosses_depenses.py`), phrase de la notice mise à jour. Suite complète : 694 tests sur 694.
**Pourquoi.** Deux passages au même magasin sur le mois (achats carte du mois précédent débités ce mois-ci) prenaient deux places de la liste.
**Déployé.** Version **1.41.7** installée chez André le même jour (contrôle de livraison passé, fonction vérifiée dans l'exe, base inchangée, titre « v1.41.7 »). Réserve : la 1.41.6 seule ; la 1.41.5 mise à la Corbeille.
**Reste.** Rien.

## 09-10-2026 — Version 1.41.6 installée chez l'auteur

**Fait.** Numéro 1.41.6 : les corrections de l'audit complet du 08-10 (base abîmée, aide
sur les dates, ligne sans montant, verdict sans solde de départ, imports, Oui / Non,
signes, graphique du Bilan, fenêtres de saisie). Exe construit (version lue dans le
fichier : 1.41.6), essayé sur une base inventée, puis installé : base de l'auteur
identique avant et après (empreinte SHA-256), titre « v1.41.6 ». Ancien exe gardé en
réserve sous le nom `Pecule.exe.avant-1.41.6`.
**Pourquoi.** Règle d'un numéro par exe installé ; voir les corrections avant la sortie de
début novembre.
**Reste.** Sortie publique de début novembre.

## 08-10-2026 (7) — Partie 3 de l'audit : design et choix de l'auteur (commits locaux)

**Fait.** Graphique d'évolution du Bilan : chiffres noirs sur le vert (5,75 pour 1, ils
étaient blancs à 3,65), dépenses au rouge de l'appli au lieu d'un brun-orange hors palette,
mois en cours marqué « Oct* » avec sa note (QtCharts ne hachure pas une barre seule ; règle
ajoutée à la charte). États vides sur une période (Catégories, Budget, camembert, listes du
Bilan) : pourquoi et quoi faire. Plus aucune boîte Oui / Non : six questions passent par
`confirmer()`, qui reçoit une option `action_par_defaut` pour ce qui se défait (suppression
annulable, archivage, tout rétablir) ; titres « Import terminé », « Import incomplet »,
« Solde de départ enregistré ». Espace insécable devant « % ». Choix de l'auteur :
`fmt_euro_signe` met le « + » aux mouvements et aux restes positifs (Bilan, Budget,
Catégories, Sous-catégories, Prévisionnel ; pas les soldes ni les colonnes Débit / Crédit) ;
« Reste à pointer » neutre ; fenêtres d'opération, de récurrence, de règle et de paramètres
qui demandent avant de se fermer si une valeur a changé (`SaisieProtegee`). 687 tests sur
687, vus en image (Bilan, Budget, Catégories, base vide).
**Pourquoi.** Fin de l'audit du jour, avant la sortie de début novembre.
**Reste.** Pas d'exe. Laissés : largeurs de colonnes fixées à la main dans les assistants
(rien de coupé constaté), vert #27AE60 des barres du Budget (exception déjà justifiée).

## 08-10-2026 (6) — Partie 2 de l'audit : imports et documentation (commits locaux)

**Fait.** Imports : le « Texte Unicode » de Windows (UTF-16) est décodé, pour le CSV, le QIF
et l'OFX ; « 12,50- » et le signe moins typographique « − » sont lus ; quand aucune
opération n'est retenue, le message cherche la cause dans le fichier même si des lignes ont
été comptées illisibles ; un QIF ou un OFX dont toutes les opérations sont illisibles le dit,
avec leur nombre ; un QIF dont l'ordre jour / mois a dû être deviné est signalé dans le
compte rendu. Notice : glossaire à « Toute la période », règles automatiques pour tous les
imports, définition du pointage reformulée. README : date du jour proposée à un compte neuf
dans Paramètres, commandes en `py`. Douze tests ajoutés, vus en échec ; 671 tests sur 671.
**Pourquoi.** Suite de l'audit du jour.
**Reste.** Pas d'exe. Laissés : replis « 01-01-2025 » écrits dans le code (sans effet, la
base pose sa date à l'ouverture), CSV renommé en .ofx (message sur les colonnes), filtre des
lignes « dépenses carte ». Partie 3 (design) et les quatre choix de l'auteur.

## 08-10-2026 (5) — Les cinq points prioritaires de l'audit corrigés (commits locaux)

**Fait.** (1) Base abîmée : message en français au démarrage, qui dit où sont les
sauvegardes et comment revenir à la plus récente, avec un bouton qui ouvre leur dossier ;
la sauvegarde du jour vérifie d'abord la base (`base_saine`, lecture seule, environ 0,07 s)
et ne copie pas une base abîmée. (2) Page d'aide de l'import CSV et message de l'appli :
« 5/1/2026 » et « 05/01/26 » sont lus, seule l'écriture « année d'abord » est refusée, et
les lignes écartées sont annoncées. (3) Une ligne datée sans montant (« SOLDE AU… ») n'est
plus une opération à 0,00 € : elle compte parmi les lignes non importées. (4) Pas de verdict
« aucun découvert prévu » tant que le solde de départ manque ; le bandeau du mois se masque
s'il n'a rien à dire. (5) Page Confidentialité, en français et en anglais : deux boutons
ouvrent le navigateur, « Votre avis » copie aussi la version de Windows. Neuf tests
ajoutés, vus en échec ; 659 tests sur 659. Vérifié sur une base inventée et sur une base
vide, en image.
**Pourquoi.** Audit du jour, avant la sortie de début novembre.
**Reste.** Pas d'exe. Partie 2 (imports qui se taisent, Notice, README), partie 3 (design),
et les quatre choix acceptés par l'auteur (« + » sur les mouvements et les restes, « Reste
à pointer » neutre, dépenses en rouge, question avant de fermer une saisie).

## 08-10-2026 (4) — Audit complet avant la sortie de début novembre (rien corrigé)

**Fait.** Audit fond et design de la 1.41.5, sans correction : 649 tests sur 649 ; contrôle
de livraison `--publication` (seuls les numéros des documents publics, attendus à la
sortie) ; captures des cinq onglets sur base inventée et sur base vide ; doc ↔ code,
charte ↔ code, nouvel utilisateur (fichiers fabriqués). Principaux écarts : ouverture d'une
base abîmée sans message compréhensible ; pages d'aide et un message de l'appli qui
annoncent « 5/1/2026 » refusé alors que l'appli l'accepte ; ligne datée sans montant
importée à 0,00 € ; bandeau « aucun découvert prévu » sans solde de départ ; chiffres
blancs sur les barres vertes du Bilan (3,65 pour 1) ; mois en cours non hachuré ; boîtes
Oui / Non.
**Pourquoi.** Sortie publique de début novembre.
**Reste.** Liste rendue à l'auteur, qui choisit les corrections.

## 08-10-2026 (3) — Version 1.41.5 installée chez l'auteur

**Fait.** Numéro 1.41.5 (constants.py, Lisez-moi.txt) : cartes et tuiles du Bilan à
12 px, « Toute la période », gris et rouge lisibles sur le crème. Contrôle de livraison
vert (649 tests sur 649), exe construit, corrections prouvées dans l'exe (lecture du
PYZ), puis installé : ancien exe gardé en `Pecule.exe.avant-1.41.5`, `_internal` mis à
jour, base identique avant et après (SHA-256), version lue dans l'exe : 1.41.5.
**Pourquoi.** Règle d'un numéro par exe installé.
**Reste.** Version non publiée (sortie de début novembre).

## 08-10-2026 (2) — Gris et rouge lisibles sur le crème

**Fait.** Le gris `#6B6B6B` (4,37 pour 1 sur le crème) devient `#666666` (4,71) et le rouge
`#C0392B` (4,46) devient `#BC3729` (4,63), partout dans le code (26 endroits). Palette du test
mise à jour, mesure sur le crème ajoutée, vues en échec ; 649 tests sur 649 ; vu en image (Opérations).
**Pourquoi.** Les deux passaient sur l'ivoire et le blanc, pas sur le crème des fenêtres et
des boîtes de dialogue ; remplacer partout évite de surveiller le fond de chaque texte.
Différence invisible à l'œil. Même changement dans les trois applis.
**Reste.** Pas d'exe.

## 08-10-2026 — « Toute la période », le nom commun aux trois applis

**Fait.** La ligne « tout voir » du menu des années s'appelle « Toute la période » (et
non plus « Toutes périodes »), comme dans les deux autres applis : `period_label`, tuile
« Mouvement — toute la période », état vide et compteur des Opérations, infobulle du
menu, confirmation de recatégorisation, et 12 mentions de la Notice. Valeur interne
`all` inchangée. Tests mis à jour et nouveau test de vocabulaire, vus en échec ; 648
tests sur 648.
**Pourquoi.** Choix de l'auteur pour la charte commune : un même nom partout.
**Reste.** Pas d'exe. Le changement ne se voit que menu ouvert ou sur « Toute la
période » : prouvé par les tests, pas par une capture.

## 07-10-2026 — Cartes et tuiles arrondies à 12 px ; design system commun

**Fait.** Un design system commun aux trois applis a été monté à partir du
code de Pécule (couleurs, typographie, espaces, neuf composants, règles
d'écriture), sous forme de page privée de l'auteur. Puis, choix de
l'auteur : les cartes gardent l'arrondi du Photovoltaïque, **12 px** au lieu
de 4. Dans le Bilan, les cartes (`carteBilan`) et les tuiles chiffrées
(`tuileKpi`, y compris quand elles sont recolorées) passent à 12 px ; l'en-tête bleu
des cartes arrondit ses deux coins du haut (11 px), sans quoi il dépassait
de la carte. Boutons, bandeaux et menus restent à 4 px. Nouveau
`tests/test_arrondi_cartes.py` (3 tests, vus en échec avant). 647 tests sur
647 sous Windows. Vérifié en image sur une base inventée.
**Pourquoi.** Un des écarts de forme entre les trois applis, en attente
depuis le 29-09.
**Reste.** Pas d'exe. Le sélecteur de période et la fin du menu restent à
trancher ; Recharges VE et le Photovoltaïque à confronter au design system.

## 04-10-2026 — Audit de design (plugin Design)

**Fait.** Les 5 onglets et 17 fenêtres capturés sur une base inventée (captures_promo),
à 1082, 1280 et 1366 px, puis relus avec la grille « design-critique » du plugin Design
et confrontés à la charte. Une douzaine d'écarts listés ; rien corrigé. Une fausse alerte
écartée par la mesure (texte de la ligne sélectionnée du récapitulatif : bien lisible).
Puis les trois priorités corrigées (deux commits locaux, 638 tests sur 638) :
types d'opération accentués à l'écran (la base garde « Prelevement ») ; tuile
« Mouvement pointé » devenue « Reste à pointer » (elle répétait le chiffre voisin),
échéances du bandeau une par ligne, Notice à jour ; courbe du solde portée à 280 px
de haut — à 200, Qt sautait une graduation sur deux (pas de 4 000 €).
**Pourquoi.** Demande de l'auteur : un regard extérieur après la relecture du 01-10.
Enfin les six autres écarts (un commit, 644 tests sur 644) : pastilles dans les Règles,
budget non entamé sans couleur au Rapport, milliers dans les cases de montant, plus de
vide dans Catégories, saisie récurrente alignée sur la saisie d'opération (mots, ordre,
liste de sous-catégories), colonnes Catégorie/Sous-catégorie/Type à la largeur de leur
contenu — libellé de 32 à ~95 px à 1082 px.
Notice alignée sur les types accentués ; version **1.41.4** construite et installée chez
l'auteur (pas de publication) : contrôle de livraison vert, corrections prouvées dans
l'exe, base inchangée (même empreinte avant et après).
**Reste.** Les trois
colonnes ne se règlent plus à la souris. Clavier non vérifié.

## 02-10-2026 (4) — Windows Defender a supprimé le zip chez un utilisateur

**Fait.** Une réponse anonyme au questionnaire dit que Windows Defender a supprimé le
zip en le prenant pour un « trojan ». Vérifié : le zip et l'installeur de la 1.41.2 sont
identiques à ceux de la release (empreintes SHA-256), et Defender à jour ne trouve rien
ni sur eux ni sur `Pecule.exe`. Sur VirusTotal en revanche, l'installeur est signalé
par 2 moteurs sur 69, dont Microsoft : `Trojan:Win32/Wacatac.B!ml`, une détection par
apprentissage automatique consultée en ligne, faux positif courant avec PyInstaller.
Deux signalements de faux positif envoyés à Microsoft : `Pecule.exe` et l'installeur.
**Pourquoi.** Defender est l'antivirus de presque tous les utilisateurs : une alerte
chez lui arrête un nouvel utilisateur avant le premier lancement, sans qu'il écrive.
**Reste.** Attendre la réponse de Microsoft. Repasser l'installeur sur VirusTotal avant
la prochaine sortie : une nouvelle version peut être reprise par la même détection.
Une note « si un antivirus bloque Pécule à tort » est prête (README et site, commit
local) : elle partira avec la sortie de début novembre, pas d'annonce à part. La même réponse trouve les polices peu contrastées : à revoir si l'avis
revient sur une version récente (la version déclarée est ancienne).

## 02-10-2026 (3) — Version 1.41.3 installée chez l'auteur : icône sans damier

**Fait.** Numéro 1.41.3 (constants.py, Lisez-moi.txt), contrôle de livraison vert
(631 tests sur 631), exe construit avec l'icône nettoyée, essayé sur une base
inventée (titre « v1.41.3 »), puis installé : ancien exe gardé en
`Pecule.exe.avant-1.41.3`, `_internal` mis à jour, `Budget.ico` du dossier
d'installation remplacé (le raccourci du Bureau le lit). Base identique avant et
après (SHA-256).
**Pourquoi.** L'icône ne change dans le programme qu'à sa reconstruction : nouvelle
version, selon la règle d'un numéro par exe installé.
**Reste.** Version non publiée (prochaine sortie). Deux anciens exe gardés en filet ;
un seul suffit.

## 02-10-2026 (2) — Images de partage refaites

**Fait.** `promo_share_1200x630.png` (l'image qui s'affiche quand on colle le lien du
site) et `promo_cover_630x500.png` refaites par `outils/couverture.py`, avec le logo
actuel (sac et jeton €). Le script retire en plus un damier presque invisible incrusté
dans `logo.png` : pixels presque transparents effacés, les autres ramenés aux trois
couleurs du logo. Poussé sur `main` à la demande de l'auteur (site seul, pas de
version) ; image servie identique à celle du dépôt.
**Pourquoi.** Elles montraient encore le logo écarté le 10-09-2026, et le damier
ressortait sur leur fond bleu nuit.
**Reste.** Le même damier était dans `logo.png` et `Budget.ico` : nettoyés le même
jour à la demande de l'auteur (`outils/nettoyer_icone.py`, sept tailles, dessin
inchangé, 631 tests), commit local. L'exe ne les porte qu'à la prochaine
construction, sous un nouveau numéro.

## 02-10-2026 — Publication de la 1.41.2

**Fait.** Version 1.41.2 publiée sur GitHub (installeur et archive), avec le site et le
manifeste Scoop. Avant : README, Lisez-moi et page de confidentialité alignés sur
l'appli (Règles auto et Ranger sous-catégories hors des onglets, compte au début de la
rangée d'onglets, « Exporter vers une autre installation » / « Fusionner un export »,
Sauvegarde externe citée) ; captures du site refaites. Le script des captures montre
le mois précédent en première quinzaine (le 2 du mois, budgets à 0 %), photographie
le Bilan sur 1200 px, et détruit les widgets remis à plus tard (des pastilles
restaient en coin de liste, sur les photos seulement). Contrôle de livraison vert,
631 tests sur 631 ; exe et installeur essayés sur une base inventée, sans trace ;
fichiers retéléchargés : empreintes identiques ; installation Scoop essayée puis
retirée. Branche de sauvegarde de l'ancien historique supprimée avant l'envoi
(copie de sécurité gardée hors du dépôt).
**Pourquoi.** L'auteur a choisi de publier Pécule seul, avant la sortie groupée de
mi-octobre prévue pour les trois applis.
**Reste.** Les deux images de partage (`promo_cover`, `promo_share`) ne sont pas
refaites par le script. Pas d'annonce faite. La mise à jour d'une ancienne
installation par l'installeur n'a pas été essayée.

## 01-10-2026 (11) — Compte en tête des onglets, deux onglets au menu ; version 1.41.2

**Fait.** Le choix du compte (« Compte : [liste] 📊 Tous les comptes ») passe
au **début** de la rangée d'onglets, à gauche de 🏠 Bilan ; le bouton « 📊 Tous »
devient « 📊 Tous les comptes » (sur la rangée, il ressemblait à un onglet).
**Règles auto** et **Sous-catégories** ne sont plus des onglets : 🧠 Règles auto
est un bouton de « Réglages », 🔖 Ranger sous-catégories une entrée du menu
« 🧹 Mettre au propre… » ; chacune s'ouvre dans sa fenêtre (1000 × 640, bouton
Fermer), construite une fois par la fenêtre principale. Il reste cinq onglets.
La barre de période ne se grise plus que sur le Prévisionnel. Notice (parties
2, 3, 4, 6 et glossaire) et README (architecture) mis à jour. Trois tests
nouveaux ou réécrits vus en échec avant le changement ; 631 tests passés.
**Pourquoi.** L'auteur : le compte commande tout l'écran, il doit se lire en
premier, et les onglets qui servent rarement encombrent la rangée. Mesures
(vraies polices, 1280 px) : sur la ligne « Période » (962 px) le compte
(289 px) ne tenait pas ; dans le menu, il le faisait déborder. Menu de gauche
649 → 683 px, sous les 689 px d'un portable 1366 × 768. Revient sur le « compte
au bout des onglets » posé plus tôt dans la journée.
**Reste.** Le menu n'a plus que 6 px de marge : un bouton de plus devra
regrouper. Catégories reste un onglet (il suit la période).

## 01-10-2026 (10) — Infobulles lisibles ; version 1.41.1

**Fait.** (commit 1219448) En essayant la 1.41.0, l'auteur a montré
l'infobulle de l'Encours carte : texte gris clair sur le beige de la page.
Deux causes, mesurées : la palette des infobulles venait du système (fond
#3C3C3C, texte #D4D4D4 sur ce poste ; `QToolTip.setPalette` manquait dans
`appliquer_theme_clair`), et la règle « fond transparent » des bandeaux
atteignait aussi leur infobulle (une infobulle reçoit les styles du widget
qui la montre et de ses parents). Correction : palette posée sur les
infobulles, règle `_bulle()` dans les bandeaux et tuiles du Bilan, infobulles
retirées des deux phrases de bandeau (elles prenaient la couleur de leur
texte ; le survol remonte au bandeau). Nouveau `tests/test_infobulles.py` :
il imite ce poste et passe en revue toutes les infobulles de la fenêtre ; vu
en échec sur l'ancien code (git stash), vert ensuite. 629/629. Numéro 1.41.1.

**Pourquoi.** Défaut présent depuis la 1.40.3 (détail de l'Encours carte au
survol), aggravé par le nouveau bandeau du mois.

Contrôle de livraison vert (629/629 ; notice relue : elle ne parle pas des
couleurs). Exe construit sans le .bat, correction lue dans son archive, lancé
sur une base inventée : « Pécule — v1.41.1 », fermeture normale. Installé :
la 1.41.0 devient `Pecule.exe.avant-1.41.1`, empreinte de `comptes.db`
identique avant et après.

**Reste.** Le Photovoltaïque et Recharges VE ne règlent pas non plus leurs
infobulles : probablement sombres chez l'auteur, à mesurer. Ménage fait à
la demande de l'auteur : les exe 1.40.4 et 1.40.3 sont à la Corbeille (vérifié) ;
seul filet, `Pecule.exe.avant-1.41.1` (l'exe 1.41.0).

## 01-10-2026 (9) — Version 1.41.0 installée chez l'auteur pour essai

**Fait.** Numéro 1.41.0 (constants.py et son historique, Lisez-moi.txt) :
bandeau du mois réuni, tris de A à Z, case Catégorie vide à la saisie,
onglets harmonisés, vocabulaire « Entrées / Sorties ». Notice relue : la barre
Période se grise dans Sous-catégories, Règles auto et Prévisionnel (elle
disait « sauf Règles »). Lisez-moi : les deux phrases qui parlaient de
« débité ou encaissé » et du bandeau « Ce mois-ci ».

**Pourquoi.** L'auteur veut essayer chez lui les changements de la relecture
de design avant de continuer.

Contrôle de livraison vert (625/625, ruff, confidentialité). Exe construit
sans le .bat ; nouveautés lues dans son archive (bandeau du mois, refus de la
règle sans catégorie, largeurs, numéro) ; lancé sur une base inventée :
« Pécule — v1.41.0 — Compte courant », fermeture normale. Installé : la 1.40.4
devient `Pecule.exe.avant-1.41.0`, `_internal` remis à jour (robocopy code 1),
empreinte de `comptes.db` identique avant et après.

**Reste.** Retour de l'auteur après essai. Deux anciens exe gardés
(`avant-1.41.0`, `avant-1.40.4`) : proposer le second à la Corbeille.

## 01-10-2026 (8) — Onglets harmonisés : largeur, boutons, vocabulaire

**Fait.** Point 3 de la relecture de design, en trois commits :
- 43911e0 — Budget, Sous-catégories, Règles auto et les deux tableaux du
  Prévisionnel occupent toute la largeur (`colonnes_sans_coupure`) : une
  colonne s'élargit (le libellé ; dans le Budget, la barre de progression),
  les chiffres prennent la largeur de leur contenu. Mesuré à 1280 px :
  aucune colonne plus étroite que son contenu ;
- b39951d — tous les boutons au-dessus du tableau (ils étaient en bas dans
  Budget et Sous-catégories, des deux côtés dans Règles auto) : actions sur
  la sélection à gauche, outil d'ensemble à droite, comme le Prévisionnel ;
- 8719526 — vocabulaire choisi par l'auteur : « Entrées / Sorties » pour
  l'argent qui bouge (bandeau du mois, Prévisionnel, Générer les échéances),
  « Revenus / Dépenses » pour les analyses ; « à débiter » reste à l'Encours
  carte. Nouveau `tests/test_vocabulaire.py`, qui relit tous les textes de
  l'interface. Choix inscrit dans la charte des applis.
Notice et README à jour. Chaque test écrit avant, vu en échec. 625/625.

**Pourquoi.** Les onglets ne se ressemblaient pas, et le même argent
s'appelait « Recettes », « rentrée », « À encaisser » ou « Encaissé » selon
l'écran.

**Reste.** Pas d'exe. Suite de la relecture : types sans accents à
l'affichage, axe du solde (pas de 4 000), Règles auto sans pastille ni phrase
d'explication, colonne « Actif » en ✔ écrit, petits textes (recherche coupée,
« Tous », « Règles auto », « Supprimer (vider) »), séparateurs « • » ailleurs
que dans le bandeau du mois.

## 01-10-2026 (7) — Tris de A à Z, catégorie vide à la saisie

**Fait.** (commit b49848e) Point 2 de la relecture de design. Catégories,
Sous-catégories et les récurrences du Prévisionnel s'ouvrent triés de A à Z
(l'indicateur de tri de Qt est décroissant tant qu'on ne lui dit rien ; le
tableau des prévisions avait déjà la parade). Les formulaires de nouvelle
opération, nouvelle règle et nouvelle récurrence ouvrent la case Catégorie
vide au lieu de « Abonnements ». En conséquence, une règle sans catégorie est
refusée (« Catégorie manquante »), y compris par « Mémoriser » dans la saisie,
l'opération restant enregistrée. Notice : un paragraphe sous « Règles auto ».
Cinq tests écrits avant et vus en échec. 620/620. Captures vérifiées.

**Pourquoi.** Une saisie validée sans toucher à la catégorie était classée
« Abonnements » sans raison ; trois tableaux commençaient par la fin de
l'alphabet, Budget par le début.

**Reste.** Pas d'exe. Suite de la relecture : types sans accents à
l'affichage, vocabulaire des entrées d'argent, tableaux pleine largeur, place
des boutons, axe du solde, Règles auto sans pastille. Hors relecture : un
motif trop court dans « Nouvelle règle » ferme la fenêtre et perd la saisie.

## 01-10-2026 (6) — Relecture de design ; haut du Bilan allégé

**Fait.** Relecture de tous les onglets avec le plugin Design (captures sur
données inventées, 1280 × 720 et 1668 × 1000, octobre et septembre) : liste
d'écarts remise à l'auteur. Premier point corrigé (commit bfe826c) : le verdict
devient la première ligne du bandeau « Ce mois-ci », qui prend sa couleur
(vert ou rouge) ; le bloc « Solde au … », qui répétait le chiffre du verdict,
est retiré ; le détail du bandeau du mois passe au survol (seule la ligne
« Prochaines », ou le résumé d'un mois clos, reste) ; l'Encours carte ne dit
plus « moins 0,00 € ». Notice et README à jour. Quatre tests écrits avant et
vus en échec ; huit anciens tests adaptés (le solde de fin se lit dans le
verdict). 615/615. Graphiques remontés d'environ 50 px à 1280 × 720 ; largeur
minimale inchangée (1082 px).

**Pourquoi.** À 1280 × 720, le haut du Bilan n'était que texte, et le solde de
fin de mois s'y lisait jusqu'à quatre fois.

**Reste.** Pas d'exe construit. Points suivants de la relecture : tris Z → A
au démarrage (Catégories, Sous-catégories, récurrences), catégorie
« Abonnements » proposée par défaut à la saisie, types sans accents à
l'affichage, vocabulaire des entrées d'argent, tableaux pleine largeur, place
des boutons, axe du solde (pas de 4 000), Règles auto sans pastille.

## 01-10-2026 (5) — Version 1.40.4 installée chez l'auteur

**Fait.** Numéro 1.40.4 (constants.py et son historique, Lisez-moi.txt) :
l'import qui reconnaît une opération renommée, et les corrections des tests
(fenêtres détruites, invite rattachée à sa fenêtre). Notice : le passage sur
les doublons du CSV le dit. Contrôle de livraison vert (611/611). Exe
construit sans le .bat, `_cles_libelle` lu dans son archive ; lancé sur une
base inventée : « Pécule — v1.40.4 », fermeture normale. Installé : la 1.40.3
devient `Pecule.exe.avant-1.40.4` (seul filet), `_internal` remis à jour
(robocopy code 1), empreinte de `comptes.db` identique avant et après. L'exe
1.40.2 (`Pecule.exe.avant-1.40.3`) est à la Corbeille, vérifié.

**Pourquoi.** Demande de l'auteur : « construis la 1.40.4, installe-la chez
moi, mets l'ancien à la corbeille ».

**Reste.** Sortie de mi-octobre.

## 01-10-2026 (4) — Import : plus de doublon pour une opération renommée

**Fait.** (commit 6d3e9c7) La clé anti-doublon par libellé ignore majuscules
et accents, et une opération déjà en base est reconnue par son libellé actuel
OU par le libellé d'origine de la banque (`libelle_op`) : `csv_import.
_cles_libelle`. Vaut pour CSV, OFX et QIF (même chemin). L'identifiant des
opérations ne change pas. Quatre tests, écrits avant et vus en échec (dont
l'import qui s'arrêtait sur « UNIQUE constraint failed » et le doublon
silencieux d'une opération importée avant le 16-09). 611/611 ; tests de
`outils-import` : 20/20.

**Pourquoi.** L'auteur a accepté la correction proposée. Le diagnostic,
parti des 23 opérations qui ne différaient que par la casse, a montré la
vraie racine : sur une copie de la base réelle (lecture seule), 673
opérations renommées n'auraient pas été reconnues en réimportant leur
relevé ; après correction, 0, et aucune clé « gonflée » qui ferait écarter
une opération neuve.

**Reste.** Pas d'exe : la 1.40.3 installée n'a pas encore cette correction.
Fiche mémoire « Import des relevés » corrigée (elle disait l'inverse).

## 01-10-2026 (3) — Écarts vus en route : fenêtres des tests, captures du site

**Fait.** (commit a75d38e) L'invite de premier lancement est rattachée à sa
fenêtre (`QTimer.singleShot(0, self, …)`) : elle mourait sans elle, et
c'est ce qui avait bloqué la suite de tests le 30-09. `conftest.py` détruit
après chaque test les fenêtres laissées ouvertes. `outils/captures_promo.py`
prend le thème et la traduction de l'appli (plus la palette du système) et
ne montre plus de fenêtre. Import inutile retiré d'un test. 607/607.
Vérifié : les en-têtes de colonnes que la mesure disait « un peu étroits »
s'affichent en entier (place réservée à la flèche de tri) — rien à corriger.

**Pourquoi.** Écarts notés pendant la relecture de design, hors de ses 23
points.

**Reste.** Diagnostic sur une copie de la base réelle (lecture seule) : 23
opérations ont une clé anti-doublon d'import qui diffère, entre le libellé
de la banque et le libellé enregistré, seulement par les majuscules (règle
des sigles courts, antérieure au 01-10) ; 16 sans référence bancaire. Une
réimportation de leur relevé pourrait les doubler. Correction proposée à
l'auteur (clé de détection insensible à la casse), pas faite.

## 01-10-2026 (2) — Version 1.40.3 installée chez l'auteur

**Fait.** Numéro 1.40.3 (constants.py et son historique, Lisez-moi.txt, dont
le passage multicomptes aligné sur le nouveau menu) : la relecture de design
des 30-09 et 01-10. Contrôle de livraison vert (603/603). Exe construit sans
le .bat ; six marqueurs des nouveautés lus dans son archive sans le lancer ;
lancé sur une base inventée (LOCALAPPDATA du brouillon) : titre
« Pécule — v1.40.3 — Compte courant », fermeture normale. Installé : ancien
exe renommé `Pecule.exe.avant-1.40.3` (la 1.40.2, seul filet), programme
copié, `_internal` remis à jour (robocopy code 3) ; empreinte SHA-256 de
`comptes.db` identique avant et après. L'exe 1.40.1
(`Pecule.exe.avant-1.40.2`) est à la Corbeille, vérifié.

**Pourquoi.** Demande de l'auteur : « construis la 1.40.3 et installe-la
chez moi, supprime l'ancien exe ».

**Reste.** README et site à aligner à la sortie de mi-octobre.

## 01-10-2026 — Relecture de design, fin : lots 3 et 4

**Fait.**
- Lot 3 (commits 44edc0c, fc5d756, 228cf6b, 759da1b) : période et date
  grisées, avec une infobulle qui dit pourquoi, sur Sous-catégories, Règles
  auto et Prévisionnel (date seule sur le Budget), raccourcis inactifs ;
  « mouvement » au lieu de « solde » dans Opérations ; le Rapport mensuel
  dit qu'il compte à la date d'achat ; états vides qui disent pourquoi et
  comment commencer (`models.EtatVide`), graphiques vides masqués ; vraies
  cases à cocher dans les cinq assistants (clic, barre d'espace) et contour
  lisible des cases dans toute l'appli (`app.StyleClair`) ; notice à 780 px
  de large ; petits mots en minuscules dans les libellés harmonisés, et
  Pré-remplir qui garde accents et sigles.
- Lot 4 (commit d8e2772) : axes des montants en euros, graduations rondes,
  jamais tronqués ; mois de l'axe en 8 pt ; légende du camembert à la
  hauteur de ses lignes.
- 600/600. Vérifié en image à 1280 px sur une base inventée (pleine et
  vide). Majuscules des libellés vérifiées sur une copie de la base réelle,
  lue sans écriture puis effacée : 47 libellés changent, seulement de casse ;
  les regroupements anti-doublon de l'import sont identiques.

**Pourquoi.** Fin des 23 points de la relecture de design ; les règles
retenues sont passées dans la charte des applis.

Puis, sur maquettes, l'auteur a choisi (commit c07d856) : un seul bouton
« 🧹 Mettre au propre… » qui ouvre les quatre outils, et le choix du compte
au bout de la rangée d'onglets — le menu passe de 856 à 649 px avec deux
comptes, la fenêtre descend toujours à 1 082 px ; le bandeau Encours carte
garde sa phrase « il reste… », le reste au survol. 603/603, vérifié en image
à 1280 × 800.

**Reste.** Aucun exe construit : nouvelle version (1.40.3) à faire pour
l'installer chez l'auteur. README, Lisez-moi et une page du site décrivent
encore l'ancien menu et « Exporter (JSON) » : à aligner à la sortie de
mi-octobre (noté dans la liste de contrôle de la publication).

## 30-09-2026 (2) — Relecture de design, suite : lots 1 et 2

**Fait.** Lot 1, textes et formats (commit 26cfa13) : espaces insécables
dans les montants, zéro sans couleur, verdict « aucun découvert prévu d'ici
le », « du … au … », Règles datées JJ/MM/AAAA, « 89 % », prévisions dans
l'ordre, « Enregistrer » au lieu de « OK », titres de boîtes précis,
« Suggérer catégories », « Chercher doublons », plus de « JSON » à l'écran.
Lot 2, couleurs (commit c9b38ac) : textes pâles passés à l'encre, bandeaux
ramenés à la palette, barres « Dépenses » en orange foncé. 573/573.
**Pourquoi.** Suite des 20 points de la relecture, demandée par l'auteur.
L'alerte « Budget dépassé » garde son rouge : c'est la couleur du danger,
comme le verdict de découvert.
**Reste.** Lot 3 (période grisée sur Sous-catégories, Règles et
Prévisionnel ; Rapport qui dit sa date ; « mouvement » dans Opérations ;
états vides ; vraies cases à cocher ; largeur de la notice ; majuscules de
l'harmonisation) et lot 4 (axes des graphiques en euros, mois abrégés,
légende rognée). Menu trop haut et bandeau Encours carte : à choisir par
l'auteur sur captures. Charte à compléter (bandeau vert, rouge du danger).

## 30-09-2026 — Relecture de design : catégories lisibles, chiffres entiers, confirmations

**Fait.** Relecture de toutes les pages et fenêtres avec les grilles du
plugin Design (critique, accessibilité, textes), confrontée à la charte des
applis ; trois points corrigés, choisis par l'auteur sur une liste de 23.
- **Catégories lisibles** : le nom s'écrit dans la couleur du texte, la
  couleur de la catégorie passe sur une pastille ronde devant lui
  (`models.pastille_categorie`, `cellule_categorie`), dans Opérations,
  Budget, Catégories, Sous-catégories, Prévisionnel, Recherche et quatre
  assistants. Écrits dans leur couleur, 13 noms sur 17 passaient sous
  4,5 pour 1 (jusqu'à 1,78).
- **Chiffres entiers à 1280 px** : dates, montants et nombres à la largeur
  de leur contenu, le libellé prend le reste (`models.colonnes_sans_coupure`,
  `colonnes_des_operations`). Corrigés : colonne Crédit hors de l'écran et
  date de valeur réduite à « ⏱ … » (Opérations, Recherche), total coupé
  (Catégories, dont la colonne Catégorie, redondante, est masquée dans le
  panneau de droite), fourchette coupée (Pré-remplir, fenêtre portée à
  1 000 px), montant coupé dans la légende du camembert du Bilan.
- **Confirmations** : neuf questions laissaient Qt mettre « Oui » par
  défaut devant une action sans retour (supprimer une règle ou une
  récurrence, vider, renommer ou nettoyer des sous-catégories, nettoyer les
  catégories, restaurer, déplacer des opérations, appliquer une règle à
  l'historique). Elles passent par `widgets.confirmer()` : « Garder » ou
  « Annuler » par défaut, bouton qui dit l'action, objet nommé
  (« Supprimer la règle « carrefour » ? »).
- Tests : `test_tableaux_lisibles.py`, `test_confirmations.py` (7 tests,
  écrits avant la correction et vus en échec) ; 559/559. Vérifié en image à
  1280 px avec les vraies polices, sur une base inventée ; 3 000 opérations
  s'affichent en 0,6 s, comme avant.

**Pourquoi.** La charte demande 4,5 pour 1 pour tout texte, une fenêtre
utilisable à 1280 px, et « Non » par défaut avant une suppression ; ces trois
écarts étaient les plus visibles et touchaient tous les utilisateurs. La
suppression d'opérations garde « Oui » par défaut, écrit exprès : elle
s'annule par le bandeau « ↩ Annuler ».

**Reste.** Les 20 autres points de la relecture : période sans effet sur
Sous-catégories, Règles auto et Prévisionnel ; même nom pour deux mouvements
différents (Bilan et Rapport mensuel) ; états vides sans phrase ; autres
textes colorés sous 4,5 (taux d'épargne, orange des dates différées, texte
noir sur la barre rouge du Budget) ; graphique d'évolution ; espace
insécable dans `fmt_euro` ; menu de gauche trop haut ; dernière ligne de la
légende du camembert rognée en hauteur à 800 px. Un test qui appelle
`processEvents()` réveille les invites de premier lancement laissées par
d'autres tests et bloque la suite : c'est ce qui a failli arriver ici.
Aucun exe construit : pas de nouveau numéro de version.

## 29-09-2026 (4) — Version 1.40.2 installée chez l'auteur

**Fait.** Numéro 1.40.2 (constants.py et son historique, Lisez-moi.txt) :
les pluriels accordés de l'entrée ci-dessous. Contrôle de livraison vert
(552/552 ; notice, Lisez-moi et README relus : aucun « (s) »). Exe lu en
1.40.2 sans le lancer, module `comptesbudget.accords` présent dans
l'archive. Installé : ancien exe renommé `Pecule.exe.avant-1.40.2`,
`_internal` synchronisé (179 fichiers des deux côtés), base identique
avant/après.
**Pourquoi.** « installe les exe chez moi ».
**Reste.** Rien : `Pecule.exe.avant-1.40.1` (l'exe 1.40.0) est parti à la
Corbeille à la demande de l'auteur ; filet unique `avant-1.40.2`.

## 29-09-2026 (3) — Pluriels accordés au lieu de « (s) »

**Fait.** Les quelque 65 textes à pluriel entre parenthèses (« 3 opération(s)
importée(s) », « suggestion(s) », « détectée(s) »…) accordent désormais avec
le nombre, adjectifs, verbes et pronoms compris (« 1 opération est
antérieure… elle n'entre pas », « 3 opérations sont antérieures… elles
n'entrent pas »). Nouveau module `comptesbudget/accords.py` (nombre,
accorde, pluriel), le même que dans les deux autres applis.
`tests/test_pluriels.py` lit tout le code de l'appli et refuse un pluriel
entre parenthèses ; `tests/test_accords.py` et un test de la question sur
les opérations antérieures au singulier et au pluriel. 552 tests passent,
ruff (F) sans remarque. Pas d'exe.
**Pourquoi.** Règle ajoutée ce jour à la charte des trois applis, après la
relecture d'un écran de l'appli Photovoltaïque. Le remplacement a été fait
par un sous-agent, puis relu ligne à ligne : sept tournures reprises
(« Son 1 opération », « il totalise » au singulier, « Compte rétabli avec
ses opérations », « son montant n'entre pas », sens d'origine gardé pour les
doublons et les sous-catégories).
**Reste.** Rien sur ce sujet.

## 29-09-2026 (2) — Version 1.40.1 installée chez l'auteur

**Fait.** Numéro 1.40.1 (vert des confirmations commun aux trois applis,
`cb0eafd`). Contrôle de livraison vert (545/545). Exe essayé sur une base de
démonstration (titre « v1.40.1 »), installé ; `comptes.db` identique avant et
après. L'exe 1.40.0 devient le filet unique (`Pecule.exe.avant-1.40.1`),
l'exe 1.39.2 part à la Corbeille.
**Pourquoi.** L'auteur : « deploie chez moi et supprime les ancien exe ».
**Reste.** Rien.

## 29-09-2026 — Vert des confirmations aligné sur les deux autres applis

**Fait.** Les confirmations de « Votre avis » et « Mise à jour » passent de
`#2E7D32` à `#18733A`, le vert de texte commun aux trois applis. Test
`test_vert_de_confirmation_commun_aux_trois_applis` (échoue sans la
correction). 545/545, commit local `dee5c90`, pas d'exe. Mesure de la taille
minimale de la fenêtre sur une copie de base : 1146 × 383 px (plafond :
onglet Prévisionnel), elle tient en moitié d'écran de 1280 px.
**Pourquoi.** Écart relevé en confrontant les trois applis à leur charte
d'interface commune (règle : exactement les mêmes couleurs partout).
**Reste.** Pas de nouveau numéro tant qu'aucun exe n'est construit. Écarts
de forme entre les trois applis (cartes, sélecteur de période, fin du menu)
présentés à l'auteur, en attente de sa décision.

## 28-09-2026 (6) — Version 1.40.0 installée chez l'auteur

**Fait.** Numéro 1.40.0 (constants.py avec son historique, Lisez-moi.txt) :
reclassement en masse, export CSV, suppression annulable, courbe du solde.
Contrôle de livraison vert (544/544). Exe construit sans le .bat (version du
fichier 1.40.0), essayé sur une base inventée : titre « Pécule — v1.40.0 »,
fermeture propre. Installé : ancien exe renommé `Pecule.exe.avant-1.40.0`
(1.39.2), exe copié (identique à celui construit), `_internal` synchronisé
(robocopy code 1) ; `comptes.db` identique avant et après.
**Pourquoi.** Demande de l'auteur : « déploie chez moi et supprime l'ancien
exe ». Deuxième chiffre monté : nouvelles fonctions.
**Reste.** `Pecule.exe.avant-rappel-sauvegarde` (1.39.1) mis à la Corbeille à
sa demande : seul filet, `Pecule.exe.avant-1.40.0`. Rien de poussé ; sortie de
mi-octobre.

## 28-09-2026 (5) — Export CSV, courbe du solde, suppression annulable

**Fait.** Les trois autres pistes de la revue des améliorations :
- **📤 Exporter** (onglet Opérations) : les lignes affichées, filtres et tri
  compris, dans un CSV pour Excel (`export_csv.py`, sans Qt) : « ; », UTF-8
  avec BOM, dates JJ/MM/AAAA, montants « -45,30 » en Débit / Crédit. Un texte
  commençant par = + - @ est précédé d'une apostrophe, pour qu'Excel n'en
  fasse pas une formule. Fichier ouvert dans Excel : message en français.
  Proposé dans Documents ; « Ouvrir le fichier » le passe au programme de
  Windows (aucun accès réseau).
- **Courbe du solde en fin de mois** (Bilan, pleine largeur sous les deux
  graphiques) : mêmes douze mois que les barres ; trait plein pour le constaté,
  pointillés pour le prévu (`_solde_fin_de_mois`, donc le même chiffre que le
  bandeau du mois) ; rien avant la date de départ ; ligne rouge du zéro en cas
  de découvert ; montant exact au survol. L'Épargne y reste (elle fait baisser
  le solde). Nom de mois court mis en commun (`_mois_court`) avec les barres.
- **Annuler une suppression** (liste des Opérations) : copie complète des
  lignes avant `delete_tx`, bandeau « ↩ Annuler la suppression » ;
  `Database.restaurer_tx` les remet et efface leur trace dans `deletions`
  (sinon une fusion JSON les supprimerait de nouveau). Le bandeau reste jusqu'à
  sa fermeture, une autre suppression ou un changement de compte : pas de
  minuterie.
Notice, README (FR et EN) et Lisez-moi complétés. Tests écrits avant le code :
`test_export_csv.py` (6), `test_annuler_suppression.py` (4), courbe dans
`test_ui_smoke.py` (1). 544/544 ; contrôle de livraison vert hors les deux
points attendus (code non commité, numéro non monté). Aperçus rendus sur la
base inventée de `captures_promo.py`, sans fenêtre.
**Pourquoi.** Demande de l'auteur : « fais les autres points à la suite ».
**Reste.** Pas de numéro ni d'exe. Seule la dernière suppression de la liste
s'annule ; l'outil Doublons et la suppression d'un compte n'y passent pas. Deux
points laissés à l'auteur, tranchés le jour même : **on ne change rien**.
L'onglet Catégories garde la date choisie (sa phrase d'explication reste), et
le solde de départ n'est pas lu dans l'OFX (ce solde est daté du
téléchargement).

## 28-09-2026 (4) — Changer la catégorie de plusieurs opérations d'un coup

**Fait.** Clic droit sur la liste des Opérations : nouveau choix « Changer la
catégorie de ces N opérations… ». Une petite fenêtre (`CategorieEnMasseDialog`,
`ui/dialogs.py`) demande la catégorie (liste ou saisie libre, comme dans le
formulaire) et la sous-catégorie ; elle est pré-remplie quand toute la
sélection est déjà rangée au même endroit, et « Appliquer » reste grisé sans
catégorie. Sous-catégorie laissée vide : l'ancienne est effacée, elle
appartenait à l'autre catégorie. Les règles auto ne sont pas touchées. Notice,
README (FR et EN) et Lisez-moi complétés. Trois tests écrits avant le code
(`test_ui_smoke.py`) ; 533/533.
**Pourquoi.** Premier point de la revue des améliorations possibles : on
pouvait déjà pointer ou supprimer toute une sélection, mais reclasser se
faisait ligne à ligne, ou par catégorie entière depuis l'onglet Catégories.
**Reste.** Pas de numéro de version ni d'exe : à la prochaine installation
chez l'auteur, puis sortie de mi-octobre. Les échéances futures d'une
récurrence gardent la catégorie de la récurrence (comme pour une modification
à l'unité). Autres pistes de la revue, non commencées : export CSV des
opérations affichées, courbe du solde sur le Bilan, « Annuler » après une
suppression ; à trancher : Catégories suit la date choisie, le Budget la date
d'achat.

## 28-09-2026 (3) — Historique public réécrit

**Fait.** Les données réelles retirées au fil des nettoyages (tests, commentaires,
notice, journal de version, ce journal, un message de commit) ont été effacées de
**toutes** les versions de l'historique, pas seulement de la dernière. Méthode :
export de l'historique, remplacement de chaque bloc neutralisé par sa version
inventée, réimport dans un dépôt à part. Preuves : contenu du sommet identique au
bit près ; aucune des valeurs retirées dans les 184 commits publics ni dans les
messages ; mêmes résultats de tests avant et après sur le sommet public. Branche
publique et 27 étiquettes renvoyées ; les 23 versions publiées gardent leurs
fichiers, dont l'archive de la 1.23.0 soumise à Winget (même empreinte en ligne
avant et après).
**Pourquoi.** Décision de l'auteur, après la même opération sur son application
photovoltaïque : une valeur retirée du dernier état restait lisible dans les
versions précédentes.
**Reste.** L'ancien sommet reste joignable chez GitHub par son numéro exact : seul
le support de GitHub peut le purger. Une sauvegarde de l'ancien historique est
gardée hors du dépôt jusqu'à la sortie de mi-octobre.

## 28-09-2026 (2) — Installée chez l'auteur (1.39.2)

**Fait.** Numéro monté à 1.39.2 (rappel de sauvegarde externe). Le contrôle
de livraison bloquait sur le test antérieur qui dépendait du jour
(`test_bilan_ne_compte_pas_deux_fois_une_echeance_generee`) : corrigé en
figeant le jour du Bilan au 10 du mois (`_fige_aujourdhui`, déjà dans le
fichier), échéance au 13. Vérifié en simulant le 29, le 31, le 1er, le 28
février et le 31 décembre : il passe ; l'ancienne version échoue bien le 29
simulé. 531/531.
Contrôle de livraison vert. Exe construit (version du fichier 1.39.2), essayé
sur une copie de la base : titre « Pécule — v1.39.2 », fermeture propre.
Installé : ancien exe renommé `Pecule.exe.avant-rappel-sauvegarde`, robocopy
code 1, `comptes.db` identique avant et après.
**Pourquoi.** Demande de l'auteur : déploiement des trois applications.
**Reste.** Rien de poussé ; sortie de mi-octobre. `Pecule.exe.avant-1.39.1`
(l'exe 1.39.0) mis à la Corbeille avec l'accord de l'auteur : seul filet,
`Pecule.exe.avant-rappel-sauvegarde` (1.39.1).

## 28-09-2026 — Rappel de sauvegarde externe sur le Bilan

**Fait.** Après chaque sauvegarde externe réussie, la date est retenue dans la
base (réglage `_meta_sauvegarde_externe_derniere`, hors synchronisation comme
les dates d'`avis.py`). Le Bilan affiche un bandeau au-delà de 30 jours, dans
le style des autres bandeaux, avec un lien « Faire une sauvegarde externe » ;
sans sauvegarde jamais faite, 30 jours après la première utilisation. Texte
commun aux trois applications : `sauvegarde_externe.rappel_sauvegarde_externe`
(même bloc, mêmes tests que Recharges VE et Gestion Photovoltaïque). Notice
§ 8 complétée. Tests : 4 dans `test_sauvegarde_externe.py`, 4 dans
`test_rappel_sauvegarde.py` (écrits avant le code).
Suite : 530 passent ; un échec antérieur et sans lien,
`test_bilan_ne_compte_pas_deux_fois_une_echeance_generee`, qui place une
échéance à aujourd'hui + 3 jours : les trois derniers jours du mois, elle
tombe le mois suivant (il échoue de même sur la version commitée).
**Pourquoi.** Demande de l'auteur, pour les trois applications.
**Reste.** Entré dans l'exe avec la 1.39.2. Le test dépendant de la date a
été corrigé au déploiement (entrée suivante). Tant qu'aucune sauvegarde externe n'a été refaite avec cette version,
le rappel dit « jamais » : les précédentes n'étaient pas notées.

## 26-09-2026 (9) — Version 1.39.1 installée chez l'auteur

**Fait.** Numéro 1.39.1 (constants.py avec son historique, Lisez-moi.txt) : les
erreurs dites en français (entrée précédente). 523/523, contrôle de livraison
vert (notice, Lisez-moi et README relus : aucun ne décrit ces messages). Exe
reconstruit sans le .bat : version de fichier 1.39.1, module des erreurs présent
dans l'archive de l'exe ; lancé sur une copie de la base de démonstration (dossier
de données redirigé) : titre « v1.39.1 », fermeture propre. Installé : ancien exe
renommé `Pecule.exe.avant-1.39.1`, exe copié (identique à celui construit),
`_internal` synchronisé ; base de l'auteur identique avant et après.
**Pourquoi.** Demande de l'auteur : déployer les trois applications chez lui.
Nouveau numéro à chaque exe déployé ; dernier chiffre seulement, ce sont des
corrections.
**Reste.** Sortie de mi-octobre. `Pecule.exe.avant-1.39.0` mis à la Corbeille
avec l'accord de l'auteur : seul filet, `Pecule.exe.avant-1.39.1`.

## 26-09-2026 (8) — Erreurs techniques dites en français

**Fait.** Nouveau module `comptesbudget/erreurs.py`, commun aux trois
applications de l'auteur (même fichier) : `erreur_en_clair(e)` dit en français
les erreurs de Python et de SQLite (fichier ouvert dans un autre programme,
disque plein, base occupée ou abîmée…) ; les messages rédigés par Pécule
passent inchangés, même quand leur classe dérive d'OSError. Branché aux six
endroits qui recopiaient l'erreur brute : import d'un relevé, « Reprendre mes
données », sauvegarde du jour (`utils.backup_db`, et son message au
démarrage), sauvegarde externe, suppression d'un compte.
`tests/test_erreurs_en_clair.py`, qui contrôle aussi le code : plus aucune
erreur recopiée telle quelle hors `print()`. Un test existant
(`test_echec_de_sauvegarde_n_est_plus_muet`) cherche désormais « disque est
plein » au lieu du mot du message d'origine : même intention. 523/523.
**Pourquoi.** Diagnostic de langue du 26-09-2026 : les textes de Pécule et les
boutons de Qt étaient déjà en français ; seules ces erreurs rares pouvaient
apparaître en anglais (« Permission denied », « database is locked »).
**Reste.** Rien de construit ni de poussé : nouveau numéro et exe si l'auteur
le demande ; sortie de mi-octobre.

## 26-09-2026 (7) — Version 1.39.0 installée chez l'auteur

**Fait.** Numéro 1.39.0 (constants.py, Lisez-moi.txt), exe reconstruit et
installé chez l'auteur, sa base vérifiée identique avant et après.
**Pourquoi.** Règle : un nouveau numéro à chaque exe déployé ; le deuxième
chiffre monte, la journée ayant changé des comportements (débit différé,
classement, imports).
**Reste.** Publication groupée de mi-octobre (README, site, Scoop restent sur la
version publiée).

## 26-09-2026 (6) — Débit différé et classement lus dans le compte

**Fait.** (`80cc328`, 487 tests)
- Détection du débit différé : au moins un achat carte sur trois, parmi les 30
  derniers, débité plus de trois jours après l'achat. Avant, un seul décalage
  suffisait, et une carte immédiate valorisée un lundi passait pour différée.
- Date proposée pour un achat carte (saisie, échéances générées, projections
  du Bilan) : jour habituel du prélèvement groupé et décalage en mois le plus
  fréquent pour ce jour d'achat, lus dans l'historique ; à défaut, le 4 du mois
  suivant. Essayé sur une vraie base : le jour reste le 4 (un lot repoussé au
  lundi ne compte pas), et les achats des derniers jours du mois partent bien
  au lot du mois d'après, ce que la règle fixe manquait.
- Classement automatique resserré (mots trop courants, Revenus réservé aux
  rentrées d'argent et placé avant la banque).
**Pourquoi.** Lot 4 du diagnostic « autres utilisateurs ».
**Reste.** Envisagé puis écarté : garder la ligne récapitulative du débit différé
quand le fichier ne détaille pas les achats — certaines banques les donnent
dans un relevé de carte séparé, ils auraient compté deux fois. Le message
d'import invite désormais à importer ce relevé. Le relevé OFX de la carte garde
le 4 du mois qui suit sa fin.

## 26-09-2026 (5) — Notice : plus de cas particulier présenté comme une règle

**Fait.** Le 4 du mois suivant est présenté pour ce qu'il est : la proposition de
Pécule pour une carte à débit différé, à corriger si la banque prélève un autre
jour (notice, rappel de saisie, glossaire qui annonçait « le 5 ou le 6 »). Le
calendrier d'un compte précis (lot carte, puis pensions quelques jours après)
devient un exemple général, dans la notice et les commentaires. Les libellés
d'une banque en ligne cités comme universels sont retirés. Le refus d'un QIF à
plusieurs comptes donne une raison à jour depuis le multicomptes. Nouveau test
`test_notice_generale.py` (474 tests).
**Pourquoi.** Lot 3 du diagnostic « autres utilisateurs ».
**Reste.** La phrase sur la ligne récapitulative du débit différé (« totalise des
achats qui figurent déjà un par un ») attend le lot 4, qui touchera au
comportement lui-même.

## 26-09-2026 (4) — Quatre défauts qui touchaient les autres utilisateurs

**Fait.** Chacun reproduit d'abord par un test (9 nouveaux, 470 au total) :
- import QIF sans aucune marque de pointage : tout est pointé, comme pour le CSV
  et l'OFX (le solde bancaire restait figé sur le solde de départ) ;
- import CSV : dates « 5/9/2026 » et « 05/09/26 » lues ; une date illisible sur
  une ligne qui porte un montant est comptée et signalée ; une date impossible
  (31-02) n'est plus enregistrée ;
- « Générer les échéances » : le report au 4 du mois suivant ne vaut que pour
  une carte à débit différé ;
- Bilan : avec une carte à débit immédiat, un achat carte saisi et pas encore
  pointé compte dans ce qui reste à passer.
**Pourquoi.** Diagnostic « ce qui ne vaut que pour l'auteur » : ces cas ne se
voient pas sur un compte à débit différé importé en CSV, mais faussent le solde
ailleurs.
**Reste.** Jour du prélèvement différé figé au 4, détection du débit différé trop
facile, ligne récapitulative écartée sans vérification, classement automatique
trop large, textes de la notice qui généralisent le cas de l'auteur.

## 26-09-2026 (3) — Montants d'exemple remplacés par des montants ronds

**Fait.** Un diagnostic « ce qui ne vaut que pour l'auteur » a relevé des
montants au centime qui ressemblaient à de vrais chiffres : dans la notice
intégrée (Catégories, verdict du Bilan, « Reste pour la carte »), l'aide de la
recherche, le journal de version de `constants.py` et quelques commentaires. Tous
remplacés par des montants inventés et ronds ; un test d'import Crédit Agricole
passe d'une cotisation réelle à 50,00 €. Aucun calcul ne change.
**Pourquoi.** Règle du dépôt public : exemples inventés et ronds dès la première
écriture. Le script de contrôle ne sait pas juger si un montant est inventé.
Deux messages de commit locaux, non publiés, qui citaient deux de ces montants
ont été réécrits avec l'accord de l'auteur, après une sauvegarde complète : les
fichiers de tous les commits sont identiques, seules ces deux lignes de message
changent ; le contrôle avant livraison est de nouveau au vert.
**Reste.** Le reste du diagnostic : défauts qui touchent
les autres utilisateurs (import QIF non pointé, dates « 5/9/2026 » écartées sans
le dire, report au 4 appliqué aux cartes à débit immédiat, jour de prélèvement
figé), notice, classement automatique.

## 26-09-2026 (2) — Un nom réel retiré d'un test, historique local réécrit

**Fait.** Le nouveau contrôle avant livraison (hors dépôt) a trouvé le nom réel
d'une entreprise dans un test de saisie (`tests/test_sens_saisie.py`), venu d'un
commit local du 17-09 que le nettoyage du matin n'avait pas repéré. Remplacé par
un nom inventé dans chaque commit non publié, avec l'accord de l'auteur et après
une sauvegarde complète. Preuves : entre l'ancien et le nouveau sommet, une seule
ligne diffère ; messages et dates des commits identiques ; la version publiée
n'est pas touchée ; 461 tests verts.
**Pourquoi.** Rien de réel ne doit partir avec la sortie de mi-octobre.
**Reste.** Relancer le contrôle juste avant la sortie, sur ce qui aura été
ajouté d'ici là.

## 26-09-2026 — Préparation de la sortie : historique à nettoyer, notes de version

**Fait.** Contrôle de tout ce qui n'est pas encore publié, avant la sortie de
mi-octobre. Les commits locaux gardent, en plus d'anciennes versions de ce
journal, des **données réelles dans un test** : les données d'essai du relevé
Crédit Agricole (`tests/test_csv_import.py`) avaient été recopiées d'un vrai
relevé d'utilisateur (titulaire, fragment de numéro de carte, références de
prélèvement, soldes, commerçants). Remplacement par des données inventées
fait. Les commits locaux ont ensuite été **réécrits** avec l'accord de l'auteur,
après une sauvegarde complète : données inventées dans chaque commit (le même
encours était aussi repris par un test d'affichage et deux commentaires de
l'import), ce journal ramené à sa version publiée dans chaque commit sauf le
dernier, qui le reçoit d'un bloc ; les commits qui ne touchaient que le journal
ont disparu (72 → 37). Preuves : l'état final ne diffère de l'ancien que par ces
remplacements, aucune donnée réelle dans l'historique local ni dans les
messages, 461 tests verts. Brouillon des notes de version 1.38 rédigé (hors
dépôt), vérifié contre le code.
**Pourquoi.** Règle du dépôt public : aucune donnée réelle, ni dans le code, ni
dans les tests, ni dans l'historique. La vérification du 25-09 ne portait que
sur ce journal.
**Reste.** Refaire la recherche juste avant le push, sur les commits ajoutés d'ici
là. Décider du sort de montants réels présents dans ce journal **depuis début
septembre** (entrées déjà publiées). Leçon : un relevé réel reçu pour reproduire
un bug ne sert que de modèle de forme ; son contenu est inventé dès le premier
commit.

## 25-09-2026 (5) — Numéro 1.38.0, installé chez l'auteur

**Fait.** `APP_VERSION` passe à 1.38.0, avec son entrée dans l'historique de
`constants.py` (tout ce qui attend la sortie de mi-octobre) et l'en-tête du
`Lisez-moi.txt`. Exe reconstruit sans le `.bat` (étapes 2 et 3 rejouées), contrôlé
(numéro 1.38.0 dans les informations du fichier et le titre de la fenêtre,
couleurs présentes dans le code embarqué, lancement et fermeture sur une copie de
la base), puis installé chez l'auteur (étape 4 à la main, ancien exe gardé à côté,
base identique avant et après). 461 tests verts.
**Pourquoi.** L'auteur voulait voir tout de suite les nouveaux fonds, avec un
numéro qui les distingue de la 1.37.0 publiée.
**Reste.** Rien de poussé. Le README, la page du site et le manifeste Scoop
gardent 1.37.0 jusqu'à la publication de mi-octobre.

## 25-09-2026 (4) — Fond du Bilan en crème, cartes en ivoire

**Fait.** Le Bilan passe du gris-bleu (`#ECEEF2`) au crème de la fenêtre
(`#ECE9D8`), et ses cartes et tuiles du blanc pur à un ivoire (`#FAF8F1`). Même
ivoire pour la Notice, le Glossaire et le rapport mensuel ; ligne de total du
Récapitulatif en crème. Les tableaux et les cases de saisie restent blancs.
Liseré des cartes foncé d'un cran (`#C8D0DC` → `#BEC7D4`) pour rester visible
sur le crème.
461 tests verts ; ruff inchangé (83 remarques, toutes antérieures).
**Pourquoi.** Le gris-bleu et le blanc pur juraient avec le crème du reste de
l'application. Mêmes couleurs dans les deux applications sœurs.
**Reste.** À publier avec la version de mi-octobre.

## 25-09-2026 (3) — Couleurs lisibles, comme dans les deux autres applications

**Fait.** Les trois applications de l'auteur suivent désormais les couleurs de
Pécule ; en les reprenant, le Photovoltaïque et Recharges VE ont dû foncer quatre
teintes pour rester lisibles. Pécule prend les mêmes, pour que les trois soient
identiques : vert des montants positifs et des coches `#18733A` (au lieu de
`#229954`, 3,5 pour 1 sur blanc, et `#1A7A3A`, 4,4 sur le crème) ; titres de
section du bandeau `#5A5A5A` (au lieu de `#6E6E6E`) ; contour des boutons du
bandeau `#808080` (au lieu de `#DCDCDC`, 1,3 pour 1) et bleu `#316AC5` au survol
(au lieu de `#9CC0E8`). Les barres vertes des graphiques et les contours de
bandeau gardent `#229954` : ce n'est pas du texte. 461 tests verts.
**Pourquoi.** Tout texte doit atteindre 4,5 pour 1 de contraste, tout contour de
bouton 3 pour 1 (règles déjà appliquées au Photovoltaïque depuis le 15-09).
**Reste.** Sortira avec la 1.38.0 à la mi-octobre.

## 25-09-2026 (2) — Deux prélèvements d'assurance renommés dans la base d'André

**Fait.** Dans la vraie base, deux lignes de juillet 2026 saisies à la main sous
des libellés du classeur (« ASS AUTO », « ASS HABITATION », sans sous-catégorie)
ont pris le libellé de leur assureur et leur sous-catégorie, comme les autres
mois. Pécule fermé, copie de la base avant ; soldes et nombre d'opérations
identiques après, intégrité vérifiée. Aucune modification de code.
**Pourquoi.** Cherchées par libellé, ces deux lignes restaient invisibles : on a
cru pendant trois semaines qu'un prélèvement annoncé par l'échéancier de
l'assureur n'avait jamais eu lieu. Le relevé PDF prouvait le contraire.
Leçon générale : vérifier un prélèvement par montant et par date, pas par
libellé.
Même séance : une sous-catégorie de remboursement écrite de deux façons
(« … soins » et « … de soins ») ramenée à une seule, même méthode et mêmes
contrôles. Puis audit des récurrences (`outils/audit_recurrences.py`, sur une
copie) : une récurrence d'achat en plusieurs fois continuait après sa dernière
échéance, sans date de fin (désactivée), et son remboursement aussi (fin posée) ;
une sous-catégorie mal accentuée se régénérait depuis une récurrence (corrigée) ;
trois échéances futures d'un second compte, saisies comme opérations réelles
pointées, redevenues des prévisions. Soldes du Bilan identiques.
**Reste.** L'outil d'audit liste aussi les récurrences désactivées : à filtrer un
jour (petite amélioration de l'outil, pas de l'application).

## 25-09-2026 — Journal neutralisé avant la sortie de mi-octobre

**Fait.** Les entrées du 13 au 24-09 citaient des noms de personnes, l'adresse
e-mail d'un utilisateur du questionnaire, un début de numéro de compte, un
fragment de numéro de carte et des soldes réels. Tout est remplacé par des
désignations neutres (« son épouse », « le second compte », « un utilisateur
du Crédit Agricole ») sans rien retirer de technique. Note de règle remise en
tête du fichier.
**Pourquoi.** Ce journal est public depuis le 31-08. La règle du 07-09 existait,
mais sa note avait disparu de l'en-tête ; rien n'avertissait plus en écrivant.
**Reste.** Les commits locaux non poussés portent encore l'ancien texte : à
réécrire avant le push de mi-octobre, avec André et après une branche de
sauvegarde. Modification pas encore commitée.

## 24-09-2026 — Libellés fusionnés dans la base d'André

**Fait.** Revue des 765 libellés de `F:\budget-app\Pecule\comptes.db` sur une
copie, puis fusion de **25 groupes** que la fenêtre « Harmoniser » ne sait pas
rapprocher (deux écritures d'un même nom : un prénom seul / le prénom suivi du nom,
E-Leclerc / Centre Leclerc, les six façons d'écrire un retrait d'espèces…).
728 opérations et 3 récurrences renommées, 765 → 720 libellés. Sauvegarde
datée avant, totaux par catégorie identiques après. Détail et liste des
libellés à ne jamais réunir : mémoire `libelles-harmonises`.
**Pourquoi.** André a repéré ces deux écritures d'un même nom dans l'aperçu
d'harmonisation ; la question valait pour toute la base.
**Reste.** Deux cas à trancher par lui : `ASS AUTO` / `ASS AUTO CLIO`, et la
ligne `ASS HABITATION` de juillet 2026. Aucune modification de code.

## 24-09-2026 — « Enregistrer et nouvelle » dans la fenêtre de saisie

**Fait.** 5e avis du questionnaire (un utilisateur de la Caisse d'Épargne,
1.37.0, 4 étoiles) : quatre demandes, dont trois portaient sur des
fonctions **déjà présentes mais invisibles** (« Tous les comptes », Inser /
Échap, barre d'espace). La quatrième manquait vraiment : le formulaire d'une
**nouvelle** opération a maintenant un bouton « Enregistrer et nouvelle »
(raccourci Ctrl+Entrée) qui enregistre puis rouvre une fenêtre vide.
`add_tx` boucle sur `_add_tx_une_fois()`, qui renvoie le drapeau `enchainer`
du dialogue ; la liste des catégories est reconstruite à chaque tour. Notice
complétée (bouton + Espace + Échap + Ctrl+Entrée). Deux tests ajoutés,
461 verts. Brouillon de réponse déposé dans Gmail, au vouvoiement.
**Pourquoi.** Saisir un relevé à la main obligeait à rouvrir la fenêtre à
chaque ligne. Le bouton n'apparaît pas à la modification : enchaîner n'y a
pas de sens.
**Reste.** Envoi du mail laissé à André. Installé chez lui le même jour
(ancien exe en `Pecule.exe.avant-enregistrer-et-nouvelle`, base intacte) ;
rien de poussé, installeur du Bureau non refait — sortira en 1.38.0 à la
mi-octobre. Refusé volontairement : recopier les
soldes de « Tous les comptes » dans le Bilan (doublon).

## 23-09-2026 — Sélecteur : « Ce mois-ci », raccourcis, rapport harmonisé

**Fait.** Barre du haut : bouton « Ce mois-ci » (grisé quand on y est) et
raccourcis Ctrl+← / Ctrl+→ / Ctrl+Origine (`QShortcut` en contexte fenêtre ;
vérifié qu'une zone de saisie garde son Ctrl+← « mot précédent »). Le rapport
mensuel remplace sa liste « Mois » par le même sélecteur,
`PeriodBar(mois_seulement=True)` : sans « Toutes périodes » ni « Toute l'année »,
sans mode de date ni archives ; changer d'année vers une année sans ce mois prend
son mois le plus récent. Le rendu en image a révélé une erreur que les tests ne
voyaient pas (mode de date choisi avant que la barre soit prête) : corrigée et
testée. Notice (rubrique 4) complétée. 8 tests
(`tests/test_selecteur_ce_mois.py`), 460 verts. Commit `1bdde08`. **Déployé chez
André** (exe toujours v1.37.0, contenu prouvé par extraction du PYZ, essai sur
base jetable ; ancien exe en `Pecule.exe.avant-ce-mois-ci` ; comptes.db identique
avant/après). Rien de poussé.
**Pourquoi.** Demande d'André : revenir au mois en cours sans rouvrir deux menus,
et le même sélecteur dans le rapport.
**Reste.** À reporter à la main dans pv-dashboard et Recharges VE (même
sélecteur, code distinct) avant la sortie de mi-octobre.

## 23-09-2026 — Audit des récurrences : jugé sur les derniers passages

**Fait.** `outils/audit_recurrences.py` ne juge plus montant et jour sur la
médiane de douze mois : un passage par mois (même sens, même sous-catégorie
quand la récurrence en a une, le plus proche du montant prévu —
`passages_mensuels`), le **montant** comparé au dernier passage, le **jour** à
la médiane des trois derniers (impair : avec 28, 28, 10, 10 la médiane tombait
au 19), écart de jour calculé à cheval sur deux mois (le 1er payé le 30 = 1
jour). Les tranches placées dans le futur sont annoncées « tranche à venir »
au lieu de récolter une fausse alerte de montant (piège n° 4). La recherche
inverse passe par `candidats_non_couverts`, le filtre du bouton Pré-remplir.
7 tests (`tests/test_audit_recurrences.py`), 452 verts. Rejoué en lecture seule
sur deux copies de la vraie base : sur la sauvegarde d'avant la correction des
pensions, les deux « JOUR prévu le 7 vs réel le 3 » sortent, et la
revalorisation d'une assurance aussi ; sur la base actuelle, plus aucune
fausse alerte de jour ni de tranche future.
**Pourquoi.** Deux versements passés du 7 au 3 depuis quatre mois n'avaient
pas été signalés : la médiane de douze mois restait au 7. C'est André qui l'a vu
sur le bandeau du Bilan.
**Reste.** Non commité (André décide). « IRRÉGULIER » reste signalé sur une
récurrence dont les opérations portent deux sous-catégories différentes selon
les mois : c'est une incohérence de classement, pas de l'outil. Un outil, pas
l'appli : rien à livrer dans l'exe.

## 23-09-2026 — Rapport mensuel ouvert sur la période choisie

**Fait.** Le rapport mensuel s'ouvre sur la période de la barre du haut :
le mois choisi (même sans opération), pour « Toute l'année » le dernier mois de
l'année qui a des opérations sans dépasser le mois en cours, pour « Toutes
périodes » le mois en cours comme avant (`_mois_de_depart` dans `report.py`).
Notice complétée. 6 tests (`tests/test_rapport_periode.py`), 445 verts. Commit
`8f0b8de`. **Déployé chez André** (exe toujours v1.37.0, contenu prouvé par
extraction du PYZ, essai sur base jetable ; ancien exe en
`Pecule.exe.avant-rapport-periode` ; comptes.db identique avant/après).
Rien de poussé.
**Pourquoi.** Demande d'André : la barre affichait Janvier 2026, le rapport
s'ouvrait sur septembre.
**Reste.** Part avec la 1.38.0 de mi-octobre.

## 23-09-2026 — Bilan : un abonnement carte sort avec le lot carte

**Fait.** Dans les prévisions du Bilan, une échéance du Prévisionnel payée par
une carte à débit différé sort maintenant au jour du lot carte du mois suivant
(`date_debit_differe`), et non le jour de l'achat : `_echeances_non_couvertes`
donne à chaque échéance `_debit` et `_carte`, et la fenêtre part du mois
d'avant pour voir les achats carte débités dans la période. Carte à débit
immédiat : rien ne change. 5 tests (`tests/test_recurrence_carte_differee.py`),
439 verts. Commit `19f03b1`. Rejoué sur une copie de la vraie base : le point
bas du 05-10 remonte exactement du montant de l'abonnement Anthropique, les
abonnements carte d'octobre partent au 04-11. **Déployé chez André** (exe
toujours v1.37.0, contenu prouvé par extraction du PYZ, essai sur base
jetable ; ancien exe en `Pecule.exe.avant-carte-differee` ; comptes.db
identique avant/après). Rien de poussé.
**Pourquoi.** André contestait le bandeau « Au plus bas ». Sur l'écart, les
quatre prélèvements des 4 et 5 du mois (assurances, eau, téléphone) étaient
justes — il les avait oubliés — ; seul l'abonnement Anthropique, payé par carte,
était compté à tort le 01-10 alors que celui de septembre était déjà dans le lot
du 05-10.
**Reste.** Part avec la 1.38.0 de mi-octobre. `date_debit_differe` prend
toujours le 4, alors que le lot réel glisse au 5 quand le 4 est un dimanche :
sans effet sur le point bas ici, laissé tel quel.

## 23-09-2026 — « Pré-remplir depuis l'historique » corrigé

**Fait.** Un clic sur « Pré-remplir depuis l'historique » avait ajouté 14
récurrences fausses dans la vraie base. Retirées par `Database.delete_recurring`
(Pécule fermé, sauvegarde prise avant) : les récurrences sont redevenues
identiques à celles du matin, les opérations n'ont pas bougé. Puis le bouton
a été corrigé (`recurring.py`, 13 tests dans `tests/test_prefill_recurrences.py`) :
- n'est proposé que ce qui passe **encore** : dernier passage à moins d'un peu
  plus d'une période (62 jours pour une mensuelle), compté depuis la dernière
  opération de l'historique et non depuis aujourd'hui ;
- montant et jour tirés des **trois derniers passages**, fréquence des six
  derniers écarts ; les échéances générées d'avance (prevue=1) ne comptent pas ;
- pré-coché seulement si les trois derniers écarts sont **réguliers** ;
- `candidats_non_couverts` écarte ce qu'une récurrence existante couvre déjà :
  même début de libellé (`_meme_operation`), ou même sens, même montant et
  même jour à trois jours près (ancien nom d'une récurrence renommée).
Rejoué sur la vraie base : aucune des 14 n'est plus proposée, rien n'est
pré-coché sur le compte courant. 434 tests verts.
**Pourquoi.** Le bouton balayait tout l'historique, sur des années : il a
repris des prélèvements arrêtés depuis longtemps et d'anciens libellés de
récurrences déjà déclarées, avec des montants moyennés sur des années, et les
a pré-cochés. Le prévisionnel sur 12 mois en était lourdement faussé.
Commit `de55618`. **Déployé chez André (20 h 40)** : exe reconstruit (toujours
v1.37.0), correction prouvée dans l'exe par extraction du PYZ, lancé sur une
copie jetable de la base, puis installé dans `F:\budget-app\Pecule` ; ancien
exe en `Pecule.exe.avant-prerempli` ; comptes.db identique avant/après.
Rien de poussé.
**Reste.** Part avec la 1.38.0 de mi-octobre. `outils/audit_recurrences.py` filtre encore les récurrences
déclarées par libellé exact ; il bénéficie déjà du filtre de fraîcheur.

## 23-09-2026 — Audit « nouvel utilisateur » (aucun code modifié)

**Fait.** Parcours d'un nouvel utilisateur rejoué sur des bases jetables (copie
du code hors du projet, car lancé depuis les sources `_data_dir()` prend le
comptes.db de la racine). 369 tests verts. Constats vérifiés en exécutant :
- Solde faux sans alerte : « Démarrer à neuf » + solde du jour saisi avec la
  date proposée 01-01 + import d'un relevé d'août → 3 800,00 € au lieu de
  1 234,56 € ; question « solde de votre compte » validée vide → 0 € accepté
  sans confirmation (Paramètres, lui, demande) ; bandeau orange qui conseille
  le 01-01 au lieu de la veille de la 1re opération.
- Import CSV : colonne des montants nommée autrement (« Somme ») → tout à
  0,00 € sans avertissement (`csv_import.py` `_date_et_montant`) ;
  « 1.234,56 » et « -650,00 € » → lignes rejetées (signalées).
- Saisie « 1.234,56 » → 1,23 € (`widgets.py:25-37`), aussi pour solde et budget.
- Bandeau « reste positif jusqu'au… » : `bilan.py:984` ne regarde que le mois
  de départ et celui d'arrivée, le mois du milieu est sauté (taxe du 15-10
  ignorée le 23-09).
- Un prélèvement reporté au 02-11 couvre les échéances d'octobre ET du 30-11
  (`recurring.py:98`).
- Restaurer (JSON) écrase les comptes sans comparer les dates (solde de
  départ, date d'archivage) → solde à 400 € au lieu de 1 800 € ; un compte
  supprimé ne revient pas avec ses opérations.
- Virements entre comptes comptés en dépenses/revenus ; « VIREMENT RECU » →
  Revenus d'office. Remboursement non déduit dans le Budget.
- Doc : le .zip n'est plus « portable » (données dans %LOCALAPPDATA%\Pecule),
  les consignes de mise à jour décrivent l'avant-1.22 ; notice Budget coupée
  par le « < » (`views/notice.py:239`) ; « Projection à 15 jours » disparue.
- Divers : TotalEnergies (stations) → Logement ; onglet Budget vide et bouton
  muet sur base vierge ; récurrence proposée « Hebdomadaire » jour 1 ; faux
  « Pécule est déjà ouvert » si le dossier n'est pas inscriptible ;
  prévisionnel « 12 mois » jusqu'au 31-08-2027 ; axe du graphique vide
  « 1, 0, 0, 0, 0 » ; taux d'épargne « 53.9 % » dans le rapport.
**Pourquoi.** Demande d'André : ce qui bloquerait un nouvel utilisateur.
Pécule a d'autres utilisateurs, dont les comptes ne ressemblent pas au sien.
**Reste.** Ordre proposé : soldes faux sans alerte, puis import à 0 €,
saisie « 1.234,56 », bandeau de découvert, doc.

**Déployé chez André (13 h 30).** Exe reconstruit (toujours v1.37.0),
contenu prouvé par extraction du PYZ, lancé sur une base d'essai, puis
installé dans `F:\budget-app\Pecule` avec le Lisez-moi ; ancien exe en
`Pecule.exe.avant-audit-nouvel-utilisateur` ; comptes.db identique avant/après.
Rien de poussé.

**Les deux choix d'André (commit 37cfc95).** Calculs faits d'abord sur sa
vraie base : exclure « Virements internes » aurait rendu le second compte absurde
(−12 000 % d'épargne) → seule « Épargne » sort des analyses (taux,
graphiques, rapport « Mis de côté ») ; la tuile Mouvement garde tout.
Remboursements déduits des budgets partout (`depense_nette_par_categorie`,
jamais sous zéro). Trois virements reçus de son épouse en 2026
reclassés Famille → Virements internes dans la vraie base, Pécule fermé,
copie de la base faite avant ; sinon le
budget Famille tombait à 0 %. Puis, sur son accord, les trois
plus anciens (2023, 2025), après une seconde copie. Inventaire : 136
montants positifs restent en Famille (surtout les versements mensuels
2018-2024 de son épouse, apports au ménage) → budget Famille à 0 % sur ces mois
passés ; laissés tels quels sur recommandation (les classeurs restent la
référence), 2026 est juste. Notice : glossaire qui conseillait
« Transaction exclue » pour les virements entre comptes (faux : ça sort du
solde) corrigé. 421 tests verts. L'audit est entièrement traité.

**Deux points techniques corrigés (commits cd8904a et d7649e8).**
Restaurer (JSON) : un compte du fichier absent de la base est rétabli en
entier (opérations, récurrences, budgets) ; ses notes de suppression sont
effacées pour ne pas ressortir dans un export ; le message nomme les comptes
rétablis et la liste des comptes de la fenêtre suit. Choix assumé : un
compte supprimé VOLONTAIREMENT revient aussi si l'on restaure un export
d'avant — mieux vaut un compte à resupprimer qu'un compte perdu.
Sauvegardes : 10 dernières + la première de chacun des 12 derniers mois
(`sauvegardes_a_garder`) ; échec → `SauvegardeImpossible`, message au
lancement, l'appli s'ouvre quand même. Chez André : 10 copies, identiques
avant/après (elles ne remontaient qu'au 11-09). Piège revu : le heredoc a
encore changé « \n » en vrais retours à la ligne dans app.py — éditer avec
l'outil Edit dès qu'il y a un antislash. 415 tests verts.

**Petits défauts de l'audit corrigés (commits 02192ea, e05b3f5 et 9656f20).** Nouvelle récurrence : Mensuelle, jour = date de début (il
la suit). TotalEnergies : facture (prélèvement, électricité, gaz, clients,
SA, Direct Énergie) en Logement, station en Transports. Rapport : « 53,9 % ».
Axe du graphique vide : 0-100 au lieu de 0-1. Prévisionnel : jusqu'à la fin
du mois en cours + 12 mois. Budget : sans ligne choisie, le bouton demande la
catégorie (base neuve comprise) ; nuance à l'audit : une catégorie budgétée
sans dépense s'affichait déjà. Démarrage : dossier des données inutilisable
→ vrai message (`DossierDonneesInutilisable`, d'après `QLockFile.error()`),
plus « déjà ouvert ». Chaque point a son test, écrit avant ; 411 verts.

**Documentation remise d'aplomb (commit 0c61415).** Lisez-moi, README,
notice (rubriques 8 et 9, phrase du Budget), site (accueil, confidentialité) :
le .zip range ses données dans %LOCALAPPDATA%\Pecule comme l'installeur ;
« portable » = comptes.db copié à côté de Pecule.exe ; mise à jour par le
.zip sans piège, sauf en portable. Notice relue telle que Qt l'affiche.
Site : en ligne seulement à la publication.

**Restaurer (JSON) corrigé (commit c44460e).** `merge_remote_into_db` :
les comptes ne sont remplacés que par plus récent (sauf compte local au
solde jamais donné, cas de la base neuve) ; les réglages globaux
« initial_balance/initial_date » du fichier ne servent plus qu'aux fichiers
sans « comptes » (un livret sans solde héritait de celui du compte
courant). Scénario de l'audit : 1 800 € au lieu de 400 €. Copie de la vraie
base restaurée dans elle-même : neutre (0 appliqué, 3 comptes identiques).
403 tests verts. Reste ouvert : un compte supprimé puis restauré revient
sans ses opérations (les pierres tombales l'emportent) — pas traité.

**Débit reporté compté pour deux échéances corrigé.** `echeances_du_mois`
fait participer au rapprochement les occurrences des mois voisins qui
tombent dans la marge de tolérance (5 jours), sans les rendre. Limité à
cette marge exprès : élargi au mois voisin entier, l'échéance du 1er
juillet « volait » le paiement anticipé du 30-07 qui revient au 1er août
(test existant). Comparaison sur une copie de la vraie base (sauvegarde
SQLite de F:\budget-app\Pecule\comptes.db) : 573 échéances 2025-2027,
aucun statut changé. Scénario de l'audit rejoué : novembre « à débiter
−250 €, fin −60 € » au lieu de 0 € et +190 €. 399 tests verts.
Non fait : choisir le débit le PLUS PROCHE quand plusieurs conviennent (le
premier trouvé est gardé) — inutile ici, à reconsidérer si un cas se
présente.

**Bandeau du prochain découvert corrigé.** `_echeances_non_couvertes`
parcourt chaque mois de la fenêtre (il ne voyait que le premier et le
dernier). Test à dates relatives : fenêtre partant le 28 du mois prochain,
qui enjambe forcément un mois entier. Scénario de l'audit rejoué dans le
Bilan le 23-09 : « négatif à partir du 15-10-2026 (−440 €) » au lieu de
« reste positif jusqu'au 07-11 ». 397 tests verts.

**Montants à la française corrigés (commit 975ad13).** Champ de saisie
(`MontantSpinBox`) : le texte reste tel que tapé, le sens du point n'est
décidé qu'à la fin (virgule présente ou plus de 2 chiffres derrière →
milliers) ; les espaces entre chiffres sont ôtées, car Qt ne les efface plus
lui-même. Testé par de vraies frappes (`QTest.keyClicks`), pas par
`setText` qui contourne le validateur. Import CSV : il applique la règle du
QIF, déplacée dans `csv_import.lire_montant`. Un ancien test prenait
« 1.234,56 » comme exemple d'illisible : remplacé par « douze euros ».
396 tests verts ; page d'aide du site corrigée (elle citait « -45,30 € »
comme cause d'échec).

**Import sans colonne de montant corrigé (commit ef54dac).** En-tête reconnue
mais ni Montant, ni Débit, ni Crédit : l'import lève une erreur qui cite les
colonnes lues, rien n'est enregistré (tout entrait à 0 €). Vérifié par la
vraie fenêtre d'import ; page d'aide du site complétée ; 383 tests verts.

**Points 2 et 3 corrigés ensuite (commit séparé).** Solde de 0 € donné à la
question du relevé : confirmation demandée (même phrase que Paramètres, mise
en commun dans `_confirmer_solde_nul`). Solde jamais donné mais opérations
présentes : le bandeau orange conseille le jour de la dernière opération et
son lien « Indiquer le solde » repose la question du relevé ; l'invite du
lancement suivant aussi ; et tout import sur un compte sans solde la pose
(ce n'est plus `action_premier_releve` seul). `test_solde_depart_question.py`
(8 tests, 5 échouaient avant) ; 381 verts. Piège rencontré : un test qui
importe sur un compte sans solde ouvre désormais une vraie boîte et bloque
la suite — il faut neutraliser `_demander_solde_releve`.

**Point 1 corrigé le même jour (commit 097e00a).** Compte sans opération ni
solde : Paramètres propose la date du JOUR au lieu du 1er janvier, et
l'accueil demande « le solde aujourd'hui ». Le relevé importé ensuite tombe
avant cette date, et « Reculer la date » (déjà là) calcule le bon départ.
`test_depart_sans_operation.py` : a échoué avant (3 800,00 € au lieu de
1 234,56 €), passe après ; 373 tests verts. Vraie fenêtre rendue : elle
affiche bien 23-09-2026. Notice mise à jour. Limite connue : une opération
datée du jour même dans le relevé compterait en plus du solde saisi (rare).

## 17-09-2026 (5) — Ouvrir toujours sur le premier compte

**Fait.** Au lancement, Pécule ouvre le **premier compte de la liste** et non
plus le dernier consulté. Pour que ce « premier » soit un choix et non l'ordre
de création, « 🏦 Mes comptes » reçoit **⬆ Monter / ⬇ Descendre**, et le compte
du haut est marqué « ouvert au lancement ». Notice complétée aux deux endroits.
Nouvelle méthode `deplacer_compte` (renumérote l'ordre, sans effet aux
extrémités). 369 tests verts, dont 3 nouveaux.
**Pourquoi.** Demande d'André : rouvrir sur un compte secondaire fait saisir au
mauvais endroit. Vérifié sur une copie de sa base : elle mémorisait le
troisième compte comme dernier compte — d'où l'import du 16-09 dans le mauvais compte. Même
esprit que l'ouverture sur le mois en cours. Le réglage `compte_courant`
continue d'être écrit (séance en cours, outils).
**Reste.** Part avec la 1.38.0 à la mi-octobre.

## 17-09-2026 (4) — Garde-fou déployé chez André

**Fait.** Exe reconstruit et installé dans `F:\budget-app\Pecule` (toujours
v1.37.0, contenu plus récent). Présence du garde-fou prouvée dans l'exe par
extraction du PYZ. `comptes.db` identique avant/après, 22 sauvegardes en place.
Ancien exe gardé en `Pecule.exe.avant-sens-saisie`.
**Pourquoi.** « Déploie chez moi » : dossier d'usage seulement, rien de poussé
sur GitHub, pas de nouvel installeur.
**Reste.** Publication en 1.38.0 à la mi-octobre.

## 17-09-2026 (3) — Garde-fou : une recette saisie en dépense

**Fait.** Le formulaire demande maintenant confirmation quand une opération qui
ressemble à une rentrée d'argent (type « Virement recu » ou « Depot d'especes »,
ou catégorie « Revenus ») est enregistrée en dépense. Bouton par défaut « Non »,
et le focus revient sur le choix du sens. Nouvelle fonction
`alerte_sens_saisie` dans `utils.py`, testée seule et à travers la fenêtre
(`tests/test_sens_saisie.py`, 4 tests) ; notice complétée. 367 tests verts.
**Pourquoi.** L'incident du jour sur un compte secondaire : rien n'empêchait
d'enregistrer un virement reçu en débit, et le solde était faux de deux fois le
montant. On n'avertit QUE dans ce sens : un type de dépense au montant positif
(remboursement, prélèvement rejeté) est courant et légitime.
**Reste.** Part avec la 1.38.0 à la mi-octobre. Rien n'est déployé chez André.

## 17-09-2026 (2) — Troisième compte : solde faux, saisie du mauvais côté

**Fait.** Le troisième compte affichait un solde faux de **deux fois** le
montant d'un virement reçu : saisi à la main le 17-09, il avait été enregistré
en dépense. André a corrigé ; solde revérifié contre le relevé (78 opérations).
**Pourquoi.** L'import a d'abord été mis hors de cause : relu dans une base
d'essai, il rend les 78 lignes au centime près. La comparaison base / relevé
par (date, montant) a isolé la seule ligne fautive.
**Reste.** Proposé à André : un avertissement quand un « Virement reçu » classé
en Revenus est enregistré avec un montant négatif. En attente de sa réponse.

## 17-09-2026 — Crédit Agricole : l'utilisateur confirme que tout fonctionne

**Fait.** L'utilisateur du Crédit Agricole a installé l'installeur du 16-09 (affiché 1.37.0, mais avec le
correctif Crédit Agricole) : il confirme que tout fonctionne.
**Pourquoi.** Retour attendu depuis le 16-09 ; le point est clos.
**Reste.** Lui faire installer la 1.38.0 à sa sortie, mi-octobre.


## 16-09-2026 — Bulle d'aide « barre d'espace » sur la colonne P

**Fait.** La colonne P (pointage) de la liste des opérations a maintenant une
bulle d'aide, sur son en-tête et sur chaque case : « Cliquer pour pointer ou
dépointer. Raccourci : barre d'espace… » (`AIDE_POINTAGE` dans
`ui/models.py`). Pour une échéance prévue (⏳), elle s'ajoute sous
l'explication existante. Test `test_bulle_aide_pointage`. 363 tests verts.
**Pourquoi.** 4e réponse au questionnaire « Votre avis » (Caisse d'Épargne,
version 1.26.0) : l'utilisateur demandait « un raccourci pour pointer une
opération ». La barre d'espace existe depuis la 1.33.0, mais rien ne la montre
à l'endroit où l'on pointe.
**Reste.** Sortira avec la 1.38.0 (mi-octobre). Installé chez André le même
jour (ancien exe en `Pecule.exe.avant-aide-pointage`, base intacte) ; rien de
poussé. `Pecule-Setup.exe` de l'utilisateur du Crédit Agricole refait et recopié sur le Bureau (testé :
pose silencieuse, lancement, désinstallation sans trace). L'auteur de l'avis n'a pas laissé d'adresse : impossible de le
prévenir.

## 16-09-2026 — Le bandeau Encours carte manquait sur le relevé Crédit Agricole

**Fait.** Sur le relevé d'un utilisateur du Crédit Agricole, le Bilan
n'affichait pas le bandeau « Encours carte ». Cause : les achats du détail,
en bas du fichier, arrivaient sans type et avec une date de valeur égale à la
date d'achat. Or le bandeau ne s'affiche que s'il repère un débit différé,
justement à cet écart de dates.

- `csv_import.py` : la ligne « Encours débité le 31 août 2026 » marque les
  achats qui la suivent : type « Carte bancaire », et date de valeur = ce
  jour-là. Réimporter le même fichier répare une base déjà importée (type et
  date de débit), sans rien ajouter.
- `csv_import.py` : le lot annoncé en tête (« Encours sur 1 carte(s)
  débité(s) en septembre; 800,00 € », montant inventé) est retenu dans `settings`, sous la clé
  `encours_carte_annonce|<compte>` : montant, jour du prélèvement (dernier
  jour ouvré du mois) et date du relevé. Aucune table n'a changé.
- `bilan.py` : ce lot entre dans les prévisions (encours, solde de fin de
  mois, prochain découvert) sous la forme d'une opération fictive qui n'est
  jamais enregistrée, ni comptée dans les dépenses ou les graphiques. Il
  disparaît une fois prélevé, ou dès que son détail est importé.
- `bilan.py` : le reste du mois ne retranche plus que les achats prélevés
  **après** la fin du mois. Pour André, rien ne change (tout part le 4). Au
  CA, le lot part le dernier jour ouvré du mois et il aurait été compté deux
  fois. En consultation, le titre donne les vraies dates de prélèvement
  (« prélevé le 31-07-2026 et le 31-08-2026 ») au lieu du 4 du mois suivant.
- 5 tests écrits avant la correction, qui échouaient tous. 362 tests passent.
  Contrôle sur le vrai fichier : solde égal à celui annoncé par la banque,
  bandeau affiché, lot du mois prélevé le 30-09-2026, et 0 ajout au réimport.

**Pourquoi.** Le CA ne fournit pas de colonne Type, et son débit différé ne
suit pas celui d'André (20 → 19, prélevé en fin de mois). Le détail du lot en
cours n'est pas dans le fichier : seul son total permet d'en parler.

**Construit et déployé le même jour (11 h)** : exe dans `F:\budget-app\Pecule`
(ancien en `Pecule.exe.avant-encours-ca`, base identique octet pour octet),
correction vérifiée dans le PYZ de l'exe. Nouveau `Pecule-Setup.exe` (SHA-256
`4630fe3b…49ee`) essayé en silence puis désinstallé sans trace, et copié sur le
Bureau à la place de l'ancien.

**Reste.** Remettre ce nouvel installeur à cet utilisateur, puis lui demander de
**réimporter le même relevé** : ses achats déjà importés seront réparés. La phrase « Mois
précédent » reste un peu optimiste au CA : les achats du 20 au 31, qui partent
avec le lot suivant, ne sont pas détaillés. Sortie publique : mi-octobre.

## 16-09-2026 — Un relevé ne pouvait pas être importé dans deux comptes

**Fait.** André importe le relevé d'un compte bancaire nouveau
dans son **second compte** au lieu d'en créer un pour lui : 75 opérations
atterrissent au mauvais endroit. Réparé sans rien supprimer — les 75
ont simplement changé de compte, vers un troisième compte créé entre-temps.
Elles ont été identifiées en comparant la base à la sauvegarde automatique du
matin (`comptes-2026-09-16.db`, antérieure à l'import), ce qui garantit qu'aucune
ancienne opération du second compte n'a été touchée : le contenu du compte est
redevenu identique au caractère près à celui d'avant l'import.

En tentant de réimporter le relevé dans le bon compte, André a mis au jour un
**vrai défaut** : `UNIQUE constraint failed: transactions.id`, aucune opération
importée. L'identifiant d'une opération se fabriquait dans `csv_import.py` à
partir de sa date, son montant et sa référence bancaire — **sans le compte**.
Le même relevé importé dans deux comptes produisait donc deux fois le même
identifiant, et l'import échouait en bloc.

- `csv_import.py` : l'identifiant porte désormais le compte en préfixe. Les
  imports OFX et QIF passent par le même chemin (`import_csv_text`) et en
  profitent sans modification.
- `tests/test_csv_import.py` : deux tests écrits **avant** la correction et qui
  échouaient bien sur le message d'André — le même relevé dans deux comptes, et
  le cas vécu du relevé importé dans le mauvais compte puis dans le bon.
- 357 tests passent.

**Pourquoi.** Rien à migrer : les opérations déjà en base gardent leur ancien
identifiant. La détection des doublons ne s'appuie jamais sur l'identifiant
stocké, mais sur des clés recalculées depuis les champs — c'est ce qui rend le
changement de formule sans danger. Seul garde-fou à préserver : un identifiant
d'opération importée doit contenir un `|`, ce par quoi `csv_import` distingue
les saisies manuelles (UUID) des lignes venues d'un relevé.

André a ensuite réimporté le relevé dans le troisième compte : **77 opérations**,
les deux lignes que le premier import avait prises à tort pour des doublons du
second compte comprises. Pécule a réglé seul la date et le solde de départ du
compte d'après la première opération du relevé.

**Exe reconstruit et déployé** dans `F:\budget-app\Pecule` à sa demande (ancien
exe gardé en `Pecule.exe.avant-id-par-compte`). Contrôles : l'exe lancé sur une
base d'essai isolée affiche « Pécule — v1.37.0 » et se ferme proprement ; le
module `comptesbudget.csv_import` **extrait de l'exe installé** référence bien
`compte_id` dans `import_csv_text` — la correction y est donc réellement, et
pas seulement dans le source ; `comptes.db` est intacte, empreinte SHA-256
identique avant et après la copie.

**Reste.** Le numéro de version n'a pas bougé (1.37.0) : le passage en 1.38.0
et la ligne du journal de version en tête de `constants.py` se feront à la
publication de mi-octobre. L'installation d'André contient donc, une fois de
plus, davantage que la version publiée.

---

## 16-09-2026 — Le mode sombre de Windows rendait Pécule illisible

**Fait.** André signale que sur un autre poste, la fenêtre d'accueil de Pécule
est écrite en **blanc sur fond clair** — donc vide à l'écran. Cause trouvée
dans `comptesbudget/app.py` : la palette partait de celle du **système**
(`pal = app.palette()`) et l'on n'y remplaçait que les **fonds** (crème
`#ECE9D8`, blanc). Sur un poste réglé en mode sombre, Qt fournit une palette
dont les **textes** sont blancs — et personne ne les rectifiait.

- `palette_claire()` construit désormais la palette **entière**, textes
  compris, sans rien emprunter au système ; `appliquer_theme_clair()` l'applique
  avec le style Fusion (les styles natifs de Windows peignent certains textes
  sans consulter la palette).
- `tests/test_theme_clair.py` (4 tests) : part d'une palette système sombre,
  applique le thème, et vérifie **4,5 pour 1** sur chaque couple fond/texte —
  plus un test qui interdit l'inverse (fond sombre, texte clair), qu'un simple
  calcul de contraste laisserait passer.
- Notice (§ 1) : une phrase dit que Pécule s'affiche toujours en clair, même si
  Windows est en mode sombre.

Mesure avant/après sur l'exe, poste sombre simulé par
`QT_QPA_PLATFORM=windows:darkmode=2` : fond de la fenêtre **RGB(94,95,94)**
avant, **RGB(236,237,235)** après. 355 tests passent. **Confirmé sur le poste
réel** le soir même : André a installé l'exe corrigé sur la machine où le
défaut se voyait — « c'est bon maintenant c'est lisible ». La simulation ne
reproduisait qu'une partie du défaut (le texte du dialogue restait noir) :
c'est le poste d'André qui tranche. Exe reconstruit et
déployé (ancien en `Pecule.exe.avant-theme-clair`, base intacte), installeur
refait et recopié sur le Bureau.

**Pourquoi.** La règle du 14-09-2026 — thème clair seul — n'était tenue qu'à
moitié : on imposait l'apparence claire des fonds en laissant Windows décider
de la couleur des lettres. Le défaut ne se voyait pas chez André, dont le poste
est réglé en clair pour les applications.

**Reste.** Le premier installeur envoyé à l'utilisateur du Crédit Agricole (lien WeTransfer du
16-09) contient encore le défaut : à renvoyer si son poste est en mode sombre.
Question ouverte pour pv-dashboard et Recharges VE, qui n'utilisent pas Qt :
un thème système sombre peut-il y changer une couleur de texte ?

---

## 16-09-2026 — Relevé Crédit Agricole : trois corrections d'import

**Fait.** Le relevé CSV d'un utilisateur du Crédit Agricole (relevé réel,
compte d'un tiers, 140 opérations) donnait 264 opérations importées. Trois
défauts, tous corrigés dans `comptesbudget/csv_import.py` :

- **Dépenses carte comptées deux fois (plusieurs milliers d'euros sur 8 mois).**
  Le fichier du CA porte, dans le compte, une ligne mensuelle « Prélèvement
  carte — DEPENSES CARTE X…. », puis liste en fin de fichier le détail de ces mêmes achats.
  Vérifié sur les huit mois : le détail égale le prélèvement au centime près.
  « depenses carte » rejoint `MOTIFS_RECAP_DEBIT_DIFFERE`.
- **Cotisation de carte perdue.** Son libellé — « Fourniture d'une
  carte de débit International à débit différé » — la faisait passer pour un
  récapitulatif. Nouvelle liste `MOTIFS_JAMAIS_RECAP` (« cotisation »,
  « fourniture ») qui l'emporte sur les motifs de récapitulatif.
- **Libellés recollés sans espace.** Le CA écrit ses libellés sur plusieurs
  lignes entre guillemets ; `csv.reader` recevait la liste des lignes et les
  collait (« PrelevementSFR - SFR - SFR Prlvt… », 200 caractères). Il reçoit
  désormais un texte via `io.StringIO`, et `_decouper_libelle` garde les deux
  premières lignes comme libellé, les suivantes (références SEPA) dans `info`.

Résultat sur le même fichier : 257 opérations, 8 récapitulatifs écartés,
cotisation conservée, libellés lisibles. 351 tests passent.

Notice (§ import) et `Lisez-moi.txt` complétés : « DEPENSES CARTE… » cité à
côté de « DEBIT DIFFERE… », et la conséquence du choix (achats gardés à leur
date d'achat) dite en clair. Puis exe reconstruit (1.37.0, le numéro ne monte
qu'à la publication), **déployé dans `F:\budget-app\Pecule`** — ancien exe en
`Pecule.exe.avant-import-credit-agricole`, empreinte de `comptes.db` identique
avant et après — et **installeur `Pecule-Setup.exe` fabriqué pour cet
utilisateur**, copié sur le Bureau. Installeur éprouvé comme le 10-09 : pose
silencieuse dans le scratchpad, lancement (titre « Pécule — v1.37.0 »),
désinstallation ; ni inscription de désinstallation ni dossier du menu
Démarrer ne subsistent.

Enfin, `docs/import-csv-credit-agricole.html` complétée : deux sous-sections au
§ 4 — le libellé sur plusieurs lignes, et le bloc des dépenses carte en fin de
fichier (les deux listes, celle qui est écartée, la cotisation qui reste). Le
§ 3 promettait « votre solde est juste dès la fin de l'import » : nuancé et
renvoyé au § 4, sinon la page se contredisait. **Une affirmation écrite puis
retirée** : le bandeau « débit différé » ne s'affiche PAS avec ce format —
`carte_a_debit_differe()` exige une opération de type carte dont la date de
valeur dépasse la date d'achat, or le CSV du CA ne porte ni colonne « type »
ni date de valeur. Page contrôlée : balises appariées, rendu relu, pas de
débordement horizontal.

**Pourquoi.** André a tranché le choix qui restait ouvert : garder **le détail
des achats** et écarter le prélèvement global — le même parti que le 05-08-2026
pour son propre relevé, pour que le budget reste détaillé par catégorie.

**Reste.** Deux conséquences assumées de ce choix, à dire à l'utilisateur : les
achats sont datés du jour d'achat, donc le solde de Pécule ne suit pas jour pour
jour celui de la banque ; et le fichier contient 8 achats de décembre 2025
mais aucun des achats déjà faits en septembre et pas encore débités. Le solde
de départ à saisir se calcule donc à partir du solde annoncé par la banque au
15-09, corrigé de ces deux écarts. Rien de poussé sur GitHub, rien de
publié : sortie mi-octobre en 1.38.0 (les nouveautés visibles déjà en attente
justifient le numéro) — la page d'aide complétée ne sera donc en ligne qu'à ce
moment-là, GitHub Pages servant `docs/` de `main`. Piste écartée faute d'un
vrai besoin : faire reconnaître au CSV du CA la date du prélèvement groupé
(dernier jour ouvré du mois, et non le 4 comme chez André) pour que le bandeau
« débit différé » fonctionne aussi avec ce format.

---

## 15-09-2026 — Sauvegarde externe (pas encore publié)

**Fait.** Bouton **💾 Sauvegarde externe** en tête de la section « Mes
données ». L'utilisateur choisit une clé USB ou un disque ; Pécule fait une
copie cohérente de la base ouverte (API de sauvegarde de SQLite, puis
`PRAGMA integrity_check`), la dépose dans « Sauvegarde Pécule AAAA-MM-JJ
HHhMM » en vérifiant son empreinte SHA-256, avec un `LISEZMOI.txt` qui
explique la remise en service. Module `comptesbudget/sauvegarde_externe.py`,
repris de Gestion Photovoltaïque, sans aucun accès réseau. Notice, rubrique 8 :
le bouton remplace le conseil « copiez `comptes.db` ailleurs ». 8 tests
(`tests/test_sauvegarde_externe.py`), 346 au total. Essai réel par le bouton
sur une base jetable : 7 tables, intégrité « ok ». Largeur minimale de la
fenêtre mesurée à 1094 px : elle tient toujours en moitié d'écran.

**Pourquoi.** André : aucune de ses trois applis ne sait sauvegarder sur un
support externe, Pécule compris. Les copies de `sauvegardes/` restent sur le
même disque que la base. Dossier choisi retenu tant que Pécule reste ouvert seulement :
Pécule n'a pas de préférences enregistrées, on n'en crée pas pour ça.

**Puis, même jour : Exporter / Restaurer (JSON) quittent le menu de gauche.**
André : « ces boutons ne sont pas importants pour un utilisateur lambda ».
Ils passent dans **⚙️ Paramètres**, partie « Avancé » (transférer ou fusionner
deux installations), et « Sauvegarde externe » reprend l'emoji 💾. Les
boutons ferment la fenêtre Paramètres AVANT d'agir : une restauration change
le solde de départ, que la fenêtre restée ouverte aurait réécrit. Messages
qui renvoyaient au « menu de gauche » corrigés (dépôt d'un .json,
« Reprendre un fichier », fin d'export), notice mise à jour (tableau des
boutons, rubrique 8, glossaire). README et page de confidentialité du site
laissés pour la publication. Deux tests ajoutés, 348 au total. Piège : le
test qui clique dans la fenêtre Paramètres faisait planter la SORTIE de
pytest (tous les tests passaient) — il détruit maintenant ses fenêtres par
`shiboken6.delete`.

**Reste.** Commits locaux, **non poussés** : rythme d'une version par mois,
sortira à la mi-octobre avec le numéro de chèque. **Installé chez André le
même soir** dans `F:\budget-app\Pecule` : exe essayé d'abord sur une copie de
la base (fermeture propre), puis `Pecule.exe` + `_internal` remplacés,
`comptes.db` identique à l'empreinte près, ancien exe gardé en
`Pecule.exe.avant-sauvegarde-externe`. L'exe porte toujours v1.37.0. À la
publication : README (lignes « 💾 Exporter (JSON) ») et
`docs/confidentialite.html`.

## 13-09-2026 — Numéro de chèque (pas encore publié)

**Fait.** Le formulaire d'opération montre un champ **« N° de chèque »** quand
le type est « Cheque » (caché sinon). Le numéro est rangé dans la colonne
`reference`, où l'import QIF le met déjà : **aucun changement de structure de
la base**. Il s'affiche dans la colonne Type (« Cheque n° 1234567 », numéro
complet en bulle d'aide) et se retrouve par la recherche. Pour un chèque
importé sans référence, `numero_cheque()` (utils.py) le lit dans le libellé de
la banque (« CHEQUE N° ...0132 », tronqué : les points sont gardés). La colonne
Type passe à 150 px, prise au Libellé (total inchangé) dans Opérations,
Recherche et Catégories ; dans Catégories, la liste des largeurs, antérieure à
la colonne « Date valeur », était décalée d'un cran : remise en ordre. Notice
complétée (section Opérations). Deux tests ajoutés ; 338 tests passent.
Fenêtre vérifiée sur une copie de la base de démo : largeur minimale 1 094 px,
identique avant et après (moitié d'écran = 1 280).
**Pourquoi.** Idée de la 3ᵉ réponse Forms (« manque numéro pour les chèques »).
La vraie base a montré que `reference` ne contient jamais de numéro de chèque
(0 des 11 chèques) mais des identifiants bancaires de prélèvements et virements
(470 opérations) : d'où la règle — le formulaire ne renvoie `reference` QUE pour
un chèque, sinon modifier un prélèvement effacerait l'identifiant qui sert à
reconnaître les doublons à l'import.
**Installé chez André** le même jour (commit `3c14240`) : exe reconstruit,
contrôlé sur une base d'essai, copié dans `F:\budget-app\Pecule` (ancien en
`Pecule.exe.avant-numero-cheque`) ; `comptes.db` vérifiée intacte (même
empreinte). Il affiche toujours « v1.37.0 ». Rien de poussé sur GitHub.
**Reste.** À publier avec la version de mi-octobre (règle
d'une version par mois) : ajouter alors l'entrée au journal de version de
`constants.py`. Non traité : l'import OFX met CHECKNUM dans la note et non
dans `reference`.

## 13-09-2026 — 3ᵉ avis Forms, et une question sur les imports ratés

**Fait.** Lu la 3ᵉ réponse du questionnaire « Pécule — votre avis » : anonyme,
sans e-mail, zip, installation OK, Banque Populaire (« b.p »), **import : Non**
sans explication, idée « manque numéro pour les chèques », version « 2.26 »
(n'existe pas). Ajouté au questionnaire une 7ᵉ question, facultative, texte
long : « Si l'import n'a pas marché, que s'est-il passé ? », avec le sous-titre
« Si possible : le type de fichier (CSV, OFX, QIF…), le message affiché, ou ce
qui manquait après l'import. » Vérifié sur le lien public : 11 questions, la 6
a toujours ses quatre choix.
**Pourquoi.** Un import raté est le pire échec possible pour Pécule, et le
questionnaire ne permettait pas de dire ce qui s'était passé ; sans adresse,
impossible de le demander à l'intéressé. Ajouter une question ne touche pas
aux réponses déjà reçues.
**Reste.** Le numéro de chèque : la colonne `reference` le reçoit déjà à
l'import (CSV BPCE ; en OFX il est aussi recopié dans la note), mais le tableau
ne l'affiche pas et la saisie manuelle la laisse vide. Candidat pour la
prochaine version (vers la mi-octobre), pas encore décidé par André.

## 13-09-2026 — Gratilog : fiche et fil passent à la 1.37.0

**Fait.** Demande de modification envoyée sur `modfile.php?lid=3695` : titre et
version 1.37.0, lien vers `v1.37.0/Pecule-Setup.exe` (testé : 38 510 669 octets
servis), taille 38 510 669, les quatre liens de la description (installeur, zip
`Pecule-1.37.0-win64.zip` testé à 54 174 420 octets, page de release) et la ligne
« v 1.37.0 » sous Changements. Deux phrases ajoutées : le récapitulatif « Tous les
comptes » et le premier lancement (import d'abord, solde ensuite). Drapeau et loupe
contrôlés, plus aucune trace de « 1.36 ». Message #12 posté dans le fil
(`topic_id=21527`) par la réponse rapide, en un seul exemplaire, signature présente.
**Pourquoi.** La demande 1.36.0 avait été validée, mais l'administratrice a changé
le lien principal pour l'installeur en gardant la taille du zip (51,52 Mo affichés).
Ce choix est conservé ; la taille déclarée est donc désormais celle de l'installeur.
Dans le fil, un membre regrettait de devoir télécharger le CSV sur le site de sa
banque : le message explique que c'est le prix de « aucune donnée ne quitte votre
ordinateur » (ni identifiants bancaires, ni agrégateur).
**Reste.** Validation par l'administratrice, puis relire la fiche champ par champ
(la taille surtout, et le `<title>` avec un paramètre anti-cache).

## 12-09-2026 — Préparation de la 1.37.0

**Fait.** Les cinq porteurs de version remontés ensemble : `APP_VERSION` et
l'entrée d'historique de `constants.py`, l'en-tête de `Lisez-moi.txt`, la ligne
de version du README, le `softwareVersion` de `docs/index.html`, le manifeste
Scoop (version, url, empreinte `eb1f6ae9…99ab`). README, Lisez-moi et page de
présentation décrivent le nouveau premier lancement et le récapitulatif « Tous
les comptes ». Exe construit sans le `.bat` (étapes 2-3 à la main), archive
(182 fichiers) et `Pecule-Setup.exe` fabriqués. Contrôles : 336 tests ; exe
lancé sur une base d'essai, titre « Pécule — v1.37.0 », fermeture propre ;
installeur joué en silencieux dans un dossier temporaire — installation,
lancement, désinstallation sans reste (inscription, menu Démarrer), base
d'essai inchangée. Manifestes Winget non touchés.
**Pourquoi.** La 1.37.0 réunit le récapitulatif « Tous les comptes », la
correction de l'archivage, le nouveau premier lancement, la proposition de
reculer la date de départ et la correction de la barre de période. Nouveautés
visibles : numéro mineur plutôt que 1.36.1.
**Publiée le soir même**, sur accord d'André : push, puis release `v1.37.0`
avec le `.zip` et `Pecule-Setup.exe`. Contrôles : les deux fichiers
retéléchargés depuis leurs adresses publiques sont identiques aux originaux,
l'archive concorde avec le manifeste Scoop ; v1.37.0 est la « latest »,
`v1.23.0` intacte ; les deux badges à 1.37.0 ; page de présentation servie
en 1.37.0. Installation d'André dans `F:\budget-app\Pecule` mise à jour
(ancien exe en `Pecule.exe.avant-1.37.0`, `comptes.db` inchangée à l'octet).
**Reste.** Rien.

## 12-09-2026 — Premier lancement : importer d'abord, le solde ensuite

**Fait.** L'accueil d'une base vide offre « Importer mon premier relevé… » (à
côté de « Reprendre mes données… » et « Démarrer à neuf »). Après l'import, une
seule question : le solde du compte au jour de la dernière opération du relevé.
Pécule règle alors la date de départ (plus ancienne opération) et le solde de
départ (solde donné − opérations pointées passées en banque ce jour-là).
`Database.bornes_operations()` / `depart_depuis_solde()`,
`MainWindow.action_premier_releve()`, notice à jour (rubrique 1 réordonnée : l'import d'abord, le réglage à la
main ensuite). 7 tests
(`tests/test_premier_releve.py`, avec un vrai CSV au format Crédit Agricole),
vus en échec avant ; 336 passent. Parcours joué par capture sur une base
d'essai : le Bilan affiche le solde donné, aucun bandeau.
**Pourquoi.** Demande d'André, après le cas d'un nouvel utilisateur (entrée
ci-dessous) : c'est demander le solde AVANT l'import qui fabrique le piège. On demande le solde à la date de la
dernière opération, pas celui du jour : sinon les opérations d'entre-deux
seraient comptées deux fois au prochain import. Lecture automatique du solde
dans le fichier écartée : formats CSV disparates, et le solde annoncé est daté
du téléchargement (piège du 01-09-2026).
**Reste.** Pas de numéro de version (1.37.0 à venir). Vu en passant et corrigé :
la barre de période restait sur « Toutes périodes » après le premier import
(`PeriodBar` consommait son placement initial sur une base encore vide ; test
ajouté). Fausse alerte : le « Cancel » d'une capture venait du script, qui ne
chargeait pas la traduction Qt (`installer_traduction_qt`). Plus tard peut-être :
pré-remplir le solde depuis l'OFX (`LEDGERBAL` + `DTASOF`).

## 12-09-2026 — Reculer la date de départ sans changer le solde du jour

**Fait.** Quand des opérations précèdent la date de départ, Pécule propose de
reculer la date à la plus ancienne, avec un solde de départ calculé pour que le
solde d'aujourd'hui reste identique (ancien solde − opérations pointées
réintégrées). La question vient après chaque import qui a ajouté des lignes, et
par le lien du bandeau orange du Bilan (qui ouvrait les Paramètres). Trois
réponses : « Reculer la date », « Régler moi-même… », « Laisser tel quel ».
Calcul dans `Database.proposition_recul_depart()` / `reculer_depart()`,
boîte dans `MainWindow.proposer_recul_depart()`, notice (rubrique 1) à jour.
9 tests (`tests/test_recul_depart.py`), écrits avant et vus en échec ;
329 tests passent. Contrôlé par capture sur une base d'essai : même solde
avant et après, bandeau disparu.
**Pourquoi.** Cas d'un nouvel utilisateur (capture du 12-09-2026, 1.33.x) : il
a saisi son solde du jour, puis importé un an de relevé CSV — 350 opérations
hors du solde. Le bandeau disait « reculez la date » sans dire
quel solde mettre en face : un calcul que personne ne fait seul. Le piège
guette tout nouvel utilisateur, puisque le solde est demandé avant l'import.
Pas de proposition si le solde de départ n'a jamais été saisi (rien à
préserver) ni s'il y a des archives (le départ effectif en dépend) : le lien
retombe alors sur les Paramètres. Les deux comptes d'André n'ont aucune
opération avant leur départ : la question ne lui sera jamais posée.
**Reste.** Pas de numéro de version. À la prochaine publication (1.37.0),
ajouter l'entrée au journal de version de `constants.py`. D'ici là, la
manœuvre à la main : Paramètres, date = plus ancienne opération, solde =
solde actuel − total annoncé par le bandeau ; le Bilan doit garder le même solde.

## 11-09-2026 — Récapitulatif « Tous les comptes »

**Fait.** Bouton « 📊 Tous les comptes » sous la liste des comptes (caché tant
qu'il n'y en a qu'un) : une fenêtre (`ui/recapitulatif.py`) donne, par compte,
le solde en banque, le non pointé, le solde comptable et la date du dernier
pointage, puis le total ; un double-clic affiche le compte. Calcul dans
`Database.soldes_compte()`, notice (rubrique 2) complétée, 7 tests
(`tests/test_recapitulatif.py`). Contrôlé sur une copie de la vraie base :
soldes identiques au Bilan de chaque compte.
**Pourquoi.** Premier vrai retour d'un utilisateur via le questionnaire
« Votre avis » : « un récapitulatif de l'ensemble des comptes serait très utile ».
La vue consolidée avait été écartée en 1.24.0 ; André l'a demandée ce jour.
Pour qu'un compte n'affiche jamais deux soldes différents, `soldes_compte`
passe par le même chemin que le Bilan au lieu d'en recopier les règles.
Installé le soir même dans `F:\budget-app\Pecule` à la demande d'André
(exe contrôlé d'abord sur une copie de la base ; ancien exe gardé en
`Pecule.exe.avant-recapitulatif` ; `comptes.db` inchangée).
**Reste.** Pas de numéro de version ni de publication : André ne veut pas
publier tout de suite. À la prochaine publication, ce sera la 1.37.0.
Anomalie repérée en chemin, **corrigée le soir même** à la demande d'André :
archiver une opération pointée datée AVANT la date de départ la faisait
entrer dans le solde (`total_archivees` ignorait la date de départ) ; et une
coupure antérieure au départ faisait « reprendre » le compte trop tôt. Deux
tests dans `tests/test_archives.py`, écrits avant la correction et vus en
échec. Soldes réels inchangés. Correction pas encore
installée dans `F:\budget-app\Pecule` (sans effet sur ses données).

## 11-09-2026 — Fiche Gratilog : demande de passage en 1.36.0

**Fait.** Demande de modification envoyée sur `modfile.php?lid=3695` : titre et
version 1.36.0, lien vers `Pecule-1.36.0-win64.zip` (testé : 54 019 353
octets servis), taille 54 019 353, et trois retouches de la description —
phrase sur le bouton « Mise à jour », mention de l'installeur (proposé sur la
page d'accueil) à côté de l'archive portable, bloc « Changements » vers la
release v1.36.0. Drapeau et loupe conservés.
**Pourquoi.** La fiche affichait encore la 1.33.1 ; un membre (jasonliu777)
avait signalé la 1.36.0 en commentaire. Le lien reste le .zip (habitude de la
fiche, public attaché au portable).
**Reste.** Validation par Sylvie Pierrard, puis relire la fiche champ par champ
(la taille surtout).

Message posté dans le fil du forum (sujet 21527, `post_id` 228327) : installeur,
bouton « Mise à jour », bouton « Votre avis », correction du Bilan. La 1.35.1
(retour du logo) volontairement passée sous silence. Réponse de remerciement
à jasonliu777 sous la fiche (commentaire 10861, en réponse au 10859).

## 10-09-2026 — Version 1.36.0 publiée (bouton « Mise à jour »)

**Fait.** Release `v1.36.0` avec `Pecule-Setup.exe` (premier installeur publié
directement sous son nom fixe) et `Pecule-1.36.0-win64.zip`. Porteurs de
version remontés (`APP_VERSION` + historique, Lisez-moi, README, JSON-LD,
manifeste Scoop). Contrôles avant publication : 311 tests ; exe et installeur
en 1.36.0 installés, lancés et désinstallés en dossier d'essai sur une copie
de la base (aucun `comptes.db` livré, icône = ancien logo). Installation
d'André en 1.36.0, ancien exe gardé en `Pecule.exe.avant-1.36.0`,
`comptes.db` inchangée.
**Pourquoi.** André a demandé la publication. Numéro 1.36.0 : nouveauté
visible (le bouton), plus le lien direct dans la notice et le Lisez-moi.
**Reste.** Winget toujours en 1.23.0 (PR #416272).

## 10-09-2026 — Bouton « 🔄 Mise à jour », sans Internet

**Fait.** Nouveau bouton « 🔄 Mise à jour » (rubrique Aide) et fenêtre
`ui/mise_a_jour.py` : la version installée, « Voir les nouveautés » (page de
la dernière release) et « Télécharger l'installeur » (lien direct), tous deux
ouverts dans le navigateur. Adresses dans `constants.py` (`PAGE_VERSIONS_URL`,
`INSTALLEUR_URL`). Notice (tableau des boutons, § 9) et `Lisez-moi.txt`
complétés. Trois tests, dont un garde-fou : aucun module de `comptesbudget`
n'importe de bibliothèque réseau.
**Pourquoi.** André voulait que Pécule annonce les nouvelles versions au
lancement. Cela exigeait une connexion à GitHub, contraire à la promesse
« aucun accès réseau » (confidentialité, site, revue Winget). Trois voies
présentées ; il a choisi « sans Internet » : pas d'annonce automatique, un
bouton qui confie la vérification au navigateur.
**Reste.** Non publié. Libellé court exprès (largeur du menu, cf. moitié
d'écran).

## 10-09-2026 — Lien direct vers l'installeur

**Fait.** L'installeur s'appelle désormais `Pecule-Setup.exe`, sans numéro
(`pecule.iss`, `faire_installeur.py`). Le fichier de la release `v1.35.1` a
été renommé sur GitHub par l'API (contenu inchangé, aucun téléchargement
perdu : il n'en avait aucun) et ses notes mises à jour. Le bouton du site, son
étape 1 d'installation, le JSON-LD (`downloadUrl`, `installUrl`) et le README
pointent vers `…/releases/latest/download/Pecule-Setup.exe` ; le `.zip` garde
un lien vers la page de la release. Lisez-moi et notice citent le nouveau nom
(ils n'arriveront chez les utilisateurs qu'à la prochaine version). Partie
anglaise du README : ligne « 📥 Download » en tête de section, et rubrique
« Install » réordonnée (installeur d'abord, avec la marche à suivre
SmartScreen ; puis `.zip` et Scoop ; `pip` en dernier). `Lisez-moi.txt` :
lien direct dans « Mise à jour » et dans « Infos » — il ne sortira qu'avec
la prochaine version, le fichier voyageant dans le `.zip` et l'installeur.
Notice intégrée, rubrique 9 : lien cliquable « Télécharger la dernière
version de l'installeur » (le `QTextBrowser` ouvre les liens dans le
navigateur), adresse écrite en clair à côté. Même réserve : il n'arrive chez
les utilisateurs qu'à la prochaine version ; l'exe d'André a été reconstruit
pour qu'il le voie dès maintenant (il affiche toujours v1.35.1).
**Pourquoi.** André voulait un lien direct vers l'installeur. Le lien
`latest/download` de GitHub exige un nom de fichier identique d'une version à
l'autre ; un lien vers le nom numéroté aurait fini par servir une vieille
version.
**Reste.** La `v1.35.0` garde son `Pecule-Setup-1.35.0.exe` : c'est de
l'historique. Ne plus jamais publier l'installeur sous un nom numéroté, sinon
le bouton du site renverra une erreur 404.

## 10-09-2026 — Version 1.35.1 : retour de l'ancien logo

**Fait.** `Budget.ico` et `docs/media/logo.png` remis dans leur état du commit
`b01cf1a` (sac d'argent + jeton €) ; release `v1.35.1` avec installeur et
`.zip`. Contrôles : 308 tests ; icône intégrée à l'exe et à l'installeur
vérifiée visuellement ; installation, lancement et désinstallation en dossier
d'essai ; les deux fichiers retéléchargés identiques au bit près, `v1.23.0`
(Winget) intacte ; release « Latest ». Installation d'André en 1.35.1, ancien
exe gardé en `Pecule.exe.avant-1.35.1`, `comptes.db` inchangée.
**Pourquoi.** André voulait que l'installeur crée la même icône que son
raccourci du Bureau. Celui-ci pointait vers un vieux `Budget.ico` resté dans
`F:\budget-app\Pecule` (les mises à jour ne remplacent pas ce fichier) : le
dessin d'avant la refonte du 11-08. Averti que ce dessin vient d'une banque
d'icônes à la licence inconnue — raison de la refonte —, il a choisi
« ancien logo partout ».
**Reste.** Les badges affichaient encore 1.35.0 juste après la publication
(cache de badgen). Si l'origine de l'icône est un jour contestée, le dessin
« euro évidé » reste disponible au commit `28f5d58`.

## 10-09-2026 — Version 1.35.0 publiée, avec l'installeur

**Fait.** Release `v1.35.0` sur GitHub avec deux fichiers :
`Pecule-Setup-1.35.0.exe` et `Pecule-1.35.0-win64.zip`. Porteurs de version
remontés (`APP_VERSION` + historique, `Lisez-moi.txt`, README, JSON-LD du
site, manifeste Scoop avec url et empreinte). Site, README, `Lisez-moi.txt`
et notice (§ 9) décrivent maintenant les deux façons d'installer et de mettre
à jour, et le passage du `.zip` à l'installeur (« Reprendre mes données »).
Contrôles : 308 tests ; exe et installeur en 1.35.0 installés, lancés et
désinstallés en dossier d'essai ; les deux fichiers retéléchargés depuis
GitHub identiques au bit près, archive `v1.23.0` (Winget) intacte ; release
marquée « Latest ». Installation d'André mise à jour en 1.35.0, ancien
programme gardé en `Pecule.exe.avant-1.35.0`, `comptes.db` inchangée.
**Pourquoi.** André a demandé de publier la nouvelle version avec
l'installeur. Numéro 1.35.0 : une nouveauté (l'installeur) plus la
correction du bandeau.
**Reste.** Manifestes Winget toujours en 1.23.0 (PR #416272 pendante). Le
lien du site mène à la page de la release : l'utilisateur y choisit le
Setup.exe dans « Assets » — un lien direct serait possible en publiant
l'installeur sous un nom sans numéro. SmartScreen inchangé.

## 10-09-2026 — Un installeur Windows (Inno Setup)

**Fait.** Inno Setup 6.7.3 installé sur le PC (winget, pour l'utilisateur).
Nouvelle recette `outils/pecule.iss` et script `outils/faire_installeur.py`,
qui reprend les contrôles de `faire_archive.py` puis produit
`dist\Pecule-Setup-X.Y.Z.exe` (38 Mo). Installation sans droits administrateur
dans `%LOCALAPPDATA%\Programs\Pecule`, raccourci menu Démarrer (Bureau en
option), inscription dans « Applications ». Mise à jour : `_internal` vidé
puis remplacé, rien d'autre. Si Pécule est ouvert, l'installeur (et le
désinstalleur) demande de le fermer ; il ne le ferme jamais de force. README
complété. Essais complets en dossier d'essai, sur une copie de la base :
installation, lancement, mise à jour (reste d'ancienne version nettoyé),
refus propre avec Pécule ouvert, désinstallation — empreinte de la base
identique à chaque étape, aucun `comptes.db` livré ni créé à côté de l'exe.
**Pourquoi.** André voulait proposer aux utilisateurs un exécutable
d'installation plutôt qu'un `.zip` à décompresser soi-même. `_data_dir()`
prévoyait déjà ce cas depuis la 1.22.0 : aucune ligne de l'appli n'a changé.
Inno Setup retenu : gratuit, standard, recette lisible.
**Reste.** Rien de publié. À la prochaine release : joindre le Setup.exe à
côté du `.zip` (qui reste, pour Scoop et Winget — `v1.23.0` intouchable), et
adapter le bouton et les instructions du site, le README et `Lisez-moi.txt`.
L'avertissement SmartScreen demeure (exe non signé) : chantier à part.
Garder l'`AppId` de `pecule.iss` à jamais, et son encodage UTF-8 avec BOM.

## 10-09-2026 — Fausse alerte « opérations antérieures à la date de départ »

**Fait.** Le bandeau orange du Bilan (« N opération(s) antérieure(s) au … »)
compare désormais la **date de valeur**, comme le calcul du solde, et non plus
la date d'opération (`_refresh_hors_solde_alert`, `ui/views/bilan.py`). Test
`test_bilan_ne_signale_pas_un_achat_carte_debite_apres_le_depart` écrit
d'abord (il échouait), puis la correction ; suite complète : 308 réussis.
Contrôlé sur une copie de la vraie base : le bandeau a disparu sur les deux
comptes.
**Pourquoi.** Après l'archivage au 31-12-2022, le compte courant affichait
« 20 opérations antérieures au 01-01-2023 » : les achats carte
de décembre 2022, débités le 04-01-2023. L'archivage (date de valeur) les
avait laissés visibles à juste titre, le solde (date de valeur) les comptait
bien, seul le bandeau (date d'achat) les croyait hors solde. Son conseil,
reculer la date de départ, les aurait comptés deux fois.
Notice mise à jour dans la foulée (c'est la date de débit qui compte). Exe
reconstruit (étapes 2-3 du `.bat` rejouées à la main), contrôlé sur une copie
de la base (« Pécule — v1.34.0 », fermeture propre), puis installé dans
`F:\budget-app\Pecule` : `comptes.db` inchangée.
**Reste.** L'exe installé porte toujours « v1.34.0 » mais contient cette
correction, non versionnée. Rien de poussé ni de publié : elle sortira avec
la prochaine version.

## 10-09-2026 — Un bouton « 💬 Votre avis » et un questionnaire en ligne

**Fait.** Questionnaire Microsoft Forms « Pécule — votre avis » créé
(10 questions facultatives : installation, banque, import, problèmes, idées,
version ; lien court `forms.cloud.microsoft/r/gBQcGGD33d`). Dans l'appli :
bouton `💬 Votre avis` en rubrique Aide (`ui/avis.py`), qui copie la version
de Pécule et de Windows puis ouvre le questionnaire dans le navigateur, avec un
lien secondaire vers les tickets GitHub. Et une **seule** invitation, deux
semaines après le premier lancement, seulement si la base contient des
opérations ; « Non merci » ne revient jamais. Ligne ajoutée au tableau du § 6
de la notice. Cinq tests ; suite complète : 307 réussis.
**Pourquoi.** Les utilisateurs ne remontent rien : le seul canal était un
ticket GitHub, qui exige un compte. Un questionnaire n'en demande pas et ne
publie aucune adresse e-mail. Pécule ne fait qu'ouvrir le navigateur, à la
demande : la promesse « ne contacte aucun serveur » reste vraie. Les deux
réglages de l'invitation portent le préfixe `_meta_` pour ne pas rajeunir
l'horodatage des réglages synchronisés.
Le lien est aussi **publié sur le site et le README** (commit `ef833e8`) :
rubrique « Un problème ? Une idée ? » et rappel après l'installation sur
l'accueil, pied de page, page « Mon relevé ne s'importe pas », contact de la
politique de confidentialité — qui précise que le questionnaire est hébergé par
Microsoft Forms. Qui échoue à installer n'ouvrira jamais l'appli : c'est là
qu'il le trouvera.
**Livré le jour même en 1.34.0** : les cinq porteurs de version remontés
(`constants.py`, JSON-LD d'`index.html`, README, `Lisez-moi.txt` — qui décrit
aussi le bouton —, manifeste Scoop), et le § 3 de la politique de
confidentialité complété, en français et en anglais : le bouton ouvre le
navigateur, l'application ne transmet rien. Exe contrôlé sur une base
d'essai (titre « Pécule — v1.34.0 », fermeture propre).
**Reste.** Attendre les premières réponses (Forms → « Voir les réponses »).

## 09-09-2026 (notices) — Les trois notices confrontées au code

**Fait.** Nouvelle règle de travail posée par André : *avant de reconstruire
l'exe et de déployer, vérifier que la notice est à jour*. Les notices des trois
applications ont donc été relues à côté du code qu'elles décrivent — menus,
libellés de boutons, fonctions ajoutées depuis la dernière relecture.

- **Pécule** : un seul écart. Le tableau « 6. Outils du menu de gauche »
  listait 14 boutons sur les 15 du menu — `📂 Reprendre un fichier` manquait.
  Il était décrit au § 9 (mise à jour), mais introuvable pour qui lit le
  tableau. Ligne ajoutée, avec la précision qu'il n'apparaît que tant que
  l'installation est vide. Le reste est fidèle, y compris les points récents :
  import pointé et classé, pointage en masse, bandeau d'encours et la
  disparition du bloc « Reste pour la carte » en 1.30.7.
- **pv-dashboard** et **Recharges VE** : rien à corriger, leurs notices ayant
  été relues le jour même (TVA autoconsommation pour l'un, audit du nouvel
  utilisateur pour l'autre).

**Pourquoi.** Une notice est figée dans l'exe jusqu'à la construction suivante :
ce qui n'y est pas au moment du `PyInstaller` reste invisible des mois durant.
La relire est donc une étape de la publication, pas une tâche de fond.

**Vérifié.** Aucun fichier source `.py` des trois projets n'a été modifié après
la construction de son exécutable : les exe en place contiennent bien les
notices actuelles. 78 tests d'interface passent après la retouche.

**Reste.** La ligne ajoutée n'est pas dans l'exe déployé. Elle partira avec la
prochaine version — cela ne justifie pas de republier la 1.33.1.

---

## 09-09-2026 (Gratilog) — Le fil rattrape sept versions, et la taille corrigee

**Fait.** Deux gestes sur Gratilog, le fil du forum etant reste a la 1.26.0 du
3 septembre alors que la 1.33.1 est publiee.

- **Message #9 poste dans le sujet** `topic_id=21527`. Un seul message pour les
  sept versions, plutot que sept annonces. Angle choisi : ce qui bloquait un
  nouvel utilisateur (le solde faux apres import faute de colonne de pointage,
  le premier releve entierement en « Non classe », l'import muet qui ne disait
  pas pourquoi), puis le pointage en masse, la fenetre qui descend a 383 px, le
  bandeau de verdict du Bilan. Et, pour ceux qui ont deja installe, le defaut
  des sauvegardes corrige en 1.33.1 — c'est la raison de mettre a jour.
- **Demande de modification de la fiche** (`modfile.php?lid=3695`) portant sur
  un seul champ : la taille annoncee etait restee a **53 843 997 octets**, celle
  de la 1.26.0, alors que l'archive 1.33.1 en fait **53 744 013**. La fiche
  elle-meme etait deja en 1.33.1, description complete, et son lien mene bien a
  l'archive publiee (redirection `visit.php` suivie jusqu'au bout).

**Le piege du titre, a ne pas prendre pour une fiche perimee.** L'onglet du
navigateur et le `<title>` de la page annoncaient « Pecule v 1.23.2 » — deux
versions majeures en arriere — pendant que le corps de la page affichait bien
1.33.1. C'est un **cache** du site : la meme URL avec un parametre en plus
(`&x=<horodatage>`) renvoie le bon titre. Rien a corriger, rien a redemander.

**Pourquoi.** Le fil est le seul endroit ou les lecteurs de Gratilog suivent un
logiciel : deux d'entre eux ont commente en aout, et l'un d'eux avait demande
le multicompte. La fiche, elle, decide de ce que le visiteur telecharge.

**Verifie.** Le message publie en un seul exemplaire (#9, compteur passe a
6 messages), signature automatique presente. Fiche relue apres la demande :
inchangee — c'est normal, une demande attend validation — drapeau `france.gif`
et ligne de la **loupe** toujours en place, les deux elements que la mémoire du
projet signale comme perdus au moindre copier-coller.

**Reste.** Attendre la validation de la taille. La relire ensuite champ par
champ : la validation du 4 septembre avait laisse de cote une partie de la
demande.

---

## 09-09-2026 (vitrine, suite) — Le texte du site remis d'aplomb

**Fait.** Les sept pages de `docs/` confrontees une a une a ce que fait
vraiment la 1.33.1. Trois affirmations etaient FAUSSES, pas seulement en
retard :

- « Le format OFX n'est pas reconnu par Pecule », dit deux fois sur la page
  Credit Mutuel — l'OFX se lit depuis la 1.26.0. La page dissuadait le
  lecteur d'un format qui marche. Sa propre balise `description` annoncait
  pourtant deja « CSV, QIF et OFX » : le corps n'avait jamais suivi.
- « Les operations arrivent NON POINTEES, a vous de les pointer d'un clic »
  (pages Credit Agricole et Credit Mutuel) — depuis la 1.31.0, un releve sans
  colonne de pointage arrive POINTE. On promettait des centaines de clics
  inutiles.
- Le bouton « 📥 Importer CSV » s'appelle « 📥 Importer un releve » depuis la
  1.23.x. Corrige sur les quatre pages qui le nommaient.

**Ajoute, parce que rien ne l'annoncait.** Les formats QIF et OFX sur la page
d'accueil (texte, `description`, JSON-LD) et sur les pages BPCE, Credit
Agricole et import-csv ; deux fiches « Plusieurs comptes » (1.24.0) et
« Archivage » (1.25.0) ; la marche a suivre pour METTRE A JOUR sans croire
avoir tout perdu (1.33.0) ; la categorisation du premier releve par motifs
integres (1.31.0).

**Corrige aussi.** Les deux messages d'erreur decrits dans « Mon releve ne
s'importe pas » ont change (diagnostic en clair depuis la 1.31.0, fichier
tableur signale depuis la 1.32.0). La politique de confidentialite parlait de
CSV et QIF seulement, ignorait les comptes multiples, et annoncait une
rotation des sauvegardes qui, depuis la 1.33.1, ne touche plus aux copies
faites a la main (versions FR et EN). Dates du `sitemap.xml` au 09-09.

**Pourquoi.** Une vitrine qui decrit une autre version que celle qu'on
telecharge coute deux fois : le visiteur renonce a ce qui marche, et celui qui
installe ne trouve pas ce qu'on lui a promis.

**Verifie.** Chaque affirmation confrontee au CODE, pas au journal de version
(`est_passee` dans `csv_import.py`, `_EST_SAUVEGARDE_AUTO` dans `utils.py`,
le filtre de fichiers de `main_window.py`, l'ordre de categorisation).
Balises des sept pages equilibrees (controle par `html.parser`), JSON-LD
relu par `json.loads`, pages servies en local et relues a l'ecran.

**Reste.** Le titre des trois guides par banque dit encore « au format CSV »
alors qu'ils mentionnent maintenant les trois formats : garde tel quel, c'est
ce que les gens tapent dans un moteur de recherche.

---

## 09-09-2026 (vitrine) — Les captures refaites pour la 1.33.1

**Fait.** Les quatre captures de `docs/media/` refaites avec
`outils/captures_promo.py`. Elles dataient du 3 septembre et montraient la
1.26 : entre-temps le selecteur de periode a ete coupe en deux (1.29.0), le
bandeau Encours carte a change de contenu (1.30.0), une tuile a ete renommee
(1.30.5) et le Budget compte a la date d'achat (1.30.2). Aucune de ces
nouveautes n'apparaissait sur la vitrine.

**Pourquoi.** Ces images sont ce qu'un visiteur regarde avant de telecharger.
Une capture en retard de sept versions annonce un autre logiciel que celui
qu'il va installer.

**Rien d'autre a refaire.** La couverture et l'image de partage
(`outils/couverture.py`) ne montrent pas l'interface — logo et texte
seulement — et `smartscreen.png` est une fenetre de Windows : elles ne
vieillissent pas avec les versions. Le HTML de la page n'a pas bouge, les
quatre fichiers portent les memes noms.

**Reste.** La page ne parle que du **CSV** pour l'import (« relevés bancaires
au format CSV »), alors que Pécule lit aussi le **QIF** et l'**OFX** depuis la
1.26.0. Signale a Andre, pas corrige.

---

## 08-09-2026 — Publication de la 1.33.0, puis 1.33.1 : les sauvegardes qui disparaissaient

**Fait.** La 1.33.0 publiée (exe reconstruit, commit, push, release, Scoop,
vitrine, installation d'André mise à jour), puis une **1.33.1** dans la foulée
pour un défaut découvert par le contrôle final.

**Le défaut.** L'installation d'André n'avait **plus aucune sauvegarde
automatique depuis le 3 septembre**. La rotation de `backup_db` gardait les
10 fichiers les plus récents en triant par NOM, sur tout ce qui commence par
`comptes-`. Or une copie manuelle `comptes-avant-quelque-chose.db` se classe
APRÈS les sauvegardes datées — « a » vient après « 2 ». Les dix copies
manuelles du dossier suffisaient donc à faire supprimer, à chaque lancement,
la sauvegarde du jour qui venait d'être créée. Le filet de sécurité était
neutralisé sans un mot. La rotation ne regarde plus que les noms datés
(`comptes-AAAA-MM-JJ.db`) ; les copies faites à la main sont ignorées.

**Vérifié.** Test écrit avant le correctif et vu échouer avec l'ancien filtre
(remis temporairement pour le prouver). Puis en conditions réelles, avec l'exe
1.33.1 : dossier rempli de dix copies manuelles, lancement, la sauvegarde du
jour est là. 302 tests.

**Pourquoi ce défaut a tenu si longtemps.** Il ne se déclenche qu'à partir de
dix copies manuelles dans le dossier — une pratique récente (les sauvegardes
« comptes-avant-… » prises avant chaque modification de données). Aucun test
ne couvrait la rotation.

**Aussi.** Le premier jet du test écrivait dans le dossier `sauvegardes` du
projet : `backup_db(path)` range ses copies dans `_data_dir()`, pas à côté du
fichier qu'on lui passe. Fichier parasite supprimé, test isolé par
`monkeypatch` sur `_data_dir`.

**Contrôles de publication** (les deux versions) : archive retéléchargée depuis
l'adresse publique et comparée au manifeste Scoop — identique ; `scoop install
pecule` réel (empreinte ok, pre_install ok, persist ok) puis désinstallation ;
badges README et vitrine à jour ; `softwareVersion` du JSON-LD servi avec un
cache-buster ; release `v1.23.0` et manifestes Winget intacts (PR #416272 non
soldée).

**Reste.** Rien. La version publiée est la **1.33.1**.

---

## 08-09-2026 — Ce que devient une installation qu'on met à jour

**Fait.** Les quatre chemins de mise à jour joués pour de vrai, puis deux
corrections.

- **Une base ancienne se migre sans perte.** Une vraie sauvegarde de juin 2026
  (avant les comptes multiples, les échéances prévues et l'archivage), remplie
  comme l'aurait fait cette version, puis ouverte par la version actuelle :
  les 4 opérations et leur somme, budget et règle retrouvés à l'identique,
  compte « Compte courant » créé avec le solde et la date d'origine, solde
  affiché juste. Une sauvegarde du jour est écrite avant même l'ouverture.
- **Le retour à une version antérieure ne détruit rien.** La 1.23.2 publiée,
  extraite du dépôt, rouvre une base écrite par la version actuelle, la lit et
  accepte un import. L'opération qu'elle ajoute n'a pas de compte (notion
  qu'elle ignore) ; au retour, la migration la rattache — vérifié, elle
  réapparaît.
- **L'archive n'écrase pas les données.** Les trois zips publiés ne contiennent
  ni `comptes.db` ni `sauvegardes/`. L'avertissement en capitales du
  `Lisez-moi.txt` (« vous écraseriez votre fichier comptes.db ») décrivait donc
  un risque que l'archive ne fait pas courir.
- **Le vrai piège**, en revanche, n'était signalé nulle part : lancer le nouvel
  exécutable depuis un AUTRE dossier (Téléchargements). Sans `comptes.db` à
  côté de lui, Pécule ouvre une base neuve dans le dossier personnel et
  s'affiche vide — de quoi croire tout perdu.

**Les deux corrections.**

1. **Reprendre un fichier.** Une base vide annonce maintenant où elle se
   trouve et propose de reprendre un `comptes.db` existant : il est copié,
   l'original n'est jamais touché, et l'écran se recharge sans redémarrer
   (`Database.rouvrir()`). Un bouton **📂 Reprendre un fichier** garde la porte
   ouverte, visible tant que l'installation est vide (`Database.est_vide()`).
   Garde-fous : fichier vérifié comme base Pécule, refus si des opérations
   existent déjà, refus si c'est le fichier déjà ouvert, retour à la base
   d'origine si la copie échoue.
2. **Le verrou de la 1.32.0 corrigé.** `setStaleLockTime(0)` faisait qu'un
   `pecule.lock` recopié avec le dossier — mise à jour, clé USB, dossier
   synchronisé — venait d'une autre machine : Qt ne peut pas savoir si son
   processus vit encore et l'aurait respecté **pour toujours**, interdisant
   tout démarrage. Délai porté à 30 s. Sur la machine, rien ne change : un test
   prouve que le numéro de processus prime sur l'âge du fichier, donc une
   fenêtre ouverte ne se fait jamais voler son verrou. `faire_archive.py`
   retire un `pecule.lock` d'essai avant de fabriquer le zip.

**Pourquoi.** C'est le moment où un logiciel de comptes peut faire le plus de
dégâts, et celui où l'utilisateur est le plus démuni : il vient de suivre une
procédure, l'écran est vide, il ne sait pas si c'est lui ou le programme.

**Vérifié.** 301 tests. Parcours complet rejoué : ancienne installation à
3 opérations, nouvel exécutable lancé ailleurs, base vide reconnue, reprise
réussie (3 opérations, solde de départ 1 500 € retrouvé), ancien fichier
intact, bouton de secours disparu ensuite, seconde reprise refusée.

**Aussi.** `Lisez-moi.txt` : l'avertissement remplacé par ce qu'il faut
vraiment éviter (supprimer l'ancien dossier avant de coller le nouveau) et par
la marche à suivre quand l'application s'ouvre vide. Même chose dans la notice
(nouvelle section 9) et dans le README. Version **1.33.0**.

**Reste.** Rien de publié : la dernière release est toujours la 1.26.0.

---

## 08-09-2026 — Le reste de l'audit du nouvel utilisateur

**Fait.** Les six points laissés ouverts le matin, traités dans l'ordre.

1. **Date de départ** : le 1er janvier de l'année en cours remplace le
   « 01-01-2025 » figé dans le code. Bases neuves seulement — une base déjà
   réglée n'est jamais réécrite, c'est vérifié par un test.
2. **Deux bandeaux sur le Bilan.** « Solde de départ non renseigné » : l'invite
   du premier lancement ne revenait plus dès qu'on l'avait fermée, et valider
   son formulaire sans y toucher enregistrait 0 € pour toujours — une
   confirmation le demande maintenant, une seule fois. « N opérations
   antérieures au JJ/MM/AAAA » : leur total sortait du solde sans un mot.
3. **Pointage en masse** : la liste passe en sélection multiple, barre d'espace
   ou clic droit pour pointer ou dépointer d'un coup ; la touche Suppr porte
   elle aussi sur toute la sélection, avec son nombre dans la question.
4. **Le menu de gauche défile.** Mesuré, pas supposé : ses seize boutons
   réclamaient 730 px et fixaient à eux seuls la hauteur minimale de la fenêtre
   à 754 px — trop pour un portable 1366 × 768. Elle tombe à 383 px, et rien ne
   change sur un grand écran (aucune barre de défilement tant qu'il y a la
   place).
5. **Une seule fenêtre à la fois** sur une même base (QLockFile) : deux
   instances se marchaient dessus en silence, et un import pouvait tomber sur
   « database is locked » — reproduit avant correction.
6. **Glisser-déposer** : un .xlsx, un .pdf ou un .json déposé sur la fenêtre
   était ignoré sans un mot, ce qui faisait croire à un glisser-déposer en
   panne. Chacun reçoit désormais son explication.

**Aussi.** Le champ Catégorie s'écrivait déjà librement — créer « Animaux »
marche, avec couleur et budget — mais rien ne le disait : infobulle sur les
trois formulaires concernés, et un paragraphe dans la notice.

**Vérifié.** 295 tests (9 de plus, chacun écrit avant son correctif). Contrôle
de bout en bout sur une installation neuve : verrou pris puis refusé au second
lancement, date de départ au 01-01-2026, 5 opérations importées et pointées,
les deux bandeaux affichés, hauteur minimale 383 px, dépointage et repointage
en masse, captures à 1280 × 800 et 1280 × 690.

**Incident.** Un premier script de capture a écrit quatre opérations d'essai
dans le `comptes.db` de la racine du projet : `sys.path.insert()` sur le
dossier du projet en fait le « dossier du programme », et le mode portable
choisit alors cette base — quoi qu'on mette dans `LOCALAPPDATA`. Base de
démonstration vide, rien de réel en jeu ; les quatre lignes ont été retirées et
l'état d'origine retrouvé (0 opération, comme la sauvegarde du 04-09). Les
scripts passent maintenant par une copie du code, hors du projet. Noté en
mémoire.

**Reste.** Version portée à **1.32.0**, rien de publié : la dernière release
est toujours la 1.26.0. Les manifestes Winget restent en 1.23.0 tant que la PR
n'est pas soldée. `comptesbudget/ui/views/bilan.py` et `tests/test_ui_smoke.py`
portaient déjà des modifications non commitées avant la séance (travail sur les
cadres du Bilan) : elles sont intactes.

---

## 08-09-2026 — Les trois obstacles du premier relevé

**Fait.** Trois corrections, trouvées en installant Pécule à neuf dans un bac à
sable et en jouant le parcours d'un nouvel utilisateur : premier lancement,
solde de départ, import du relevé de sa banque, lecture du Bilan.

1. **Les opérations importées sont pointées** quand le relevé n'a pas de
   colonne « Pointage » — le cas de presque toutes les banques hors BPCE. Le
   « Solde bancaire réel » du Bilan ne compte que les opérations pointées : sur
   un relevé Crédit Agricole d'essai, il restait figé sur le solde de départ,
   loin du solde réel du compte. Quand la colonne existe,
   elle garde le dernier mot : une ligne « en attente » reste non pointée.
2. **Le classement par motifs s'applique à l'import.** Les motifs intégrés
   (« carrefour » → Alimentation, « edf » → Logement) ne servaient qu'au bouton
   « Harmoniser » : le premier relevé arrivait donc à 100 % en « Non classé ».
   Ils passent maintenant en **dernier** recours, après la catégorie fournie par
   la banque, les règles de l'utilisateur et l'habitude du libellé.
3. **Un import qui ne lit rien dit pourquoi.** Nouvelle fonction
   `diagnostiquer_releve()` : séparateur virgule (Revolut, N26), colonnes
   portant d'autres noms (Boursorama et sa colonne « label »), dates hors du
   format JJ/MM/AAAA. Elle nourrit à la fois le message d'erreur d'en-tête —
   qui ne disait que « En-tête CSV introuvable » — et le compte rendu d'un
   import à zéro opération, jusque-là muet.

**Pourquoi.** Le banc d'essai a joué onze formats de relevés français : sept
passaient, trois échouaient, un s'importait à zéro ligne en silence. Ce qui
marchait chez André marchait parce que la Caisse d'Épargne fournit la colonne
« Pointage » — personne d'autre ne l'a. Les trois défauts se cumulaient sur le
même écran : solde figé, camembert « 100 % Non classé », message d'erreur
opaque. C'est la première impression du logiciel.

**Vérifié.** 286 tests (11 nouveaux, chacun écrit avant son correctif et vu
échouer). Parcours rejoué de bout en bout dans le bac à sable : solde juste,
quatre catégories réparties, camembert et sources de revenus
remplis. Les quatre messages d'import contrôlés en interceptant les boîtes de
dialogue. Notice rendue sans erreur, balises équilibrées.

**Aussi.** README (FR et EN), `Lisez-moi.txt` et la notice intégrée mis
d'accord avec le nouveau comportement — la notice décrivait le pointage
automatique comme réservé aux relevés à colonne « Pointage ». Version portée à
**1.31.0** avec son entrée d'historique dans `constants.py`.

**Reste.** Les autres points relevés pendant l'audit, non traités : la date de
départ figée au 01-01-2025 (un clic sur OK au premier lancement enregistre 0 €
pour toujours, et l'invite ne revient plus) ; l'historique antérieur à cette
date exclu du solde sans un mot ; le pointage impossible en masse (sélection
simple dans la liste) ; la création d'une catégorie possible mais documentée
nulle part ; la fenêtre qui réclame 754 px de haut, trop pour un portable
1366×768 ; deux fenêtres ouvertes sur la même base qui se marchent dessus
(« database is locked » reproduit). Rien n'est publié : la dernière release
reste la 1.26.0.

---

## 08-09-2026 — Colonnes alignées dans les trois cadres du Bilan

**Fait.** Les trois listes du bas du Bilan (dépenses par catégorie, sources de
revenus, plus grosses dépenses) posent maintenant leurs lignes dans une grille
commune au lieu d'une rangée indépendante par ligne. Les quatre colonnes —
pastille, libellé, pourcentage ou date, montant — sont alignées d'une ligne à
l'autre, et les montants cadrés à droite du cadre.

**Pourquoi.** Chaque ligne calculait ses largeurs dans son coin : les
pourcentages et les dates se décalaient, et les libellés n'avaient pas deux
fois la même longueur. Une grille laisse Qt donner à chaque colonne la largeur
de son contenu le plus large, pour toutes les lignes à la fois.

**Aussi.** Les pastilles n'étaient pas centrées sur leur ligne : c'était le
caractère « ● » d'une police plus grande que celle du libellé, posé sur sa
propre ligne de base. Remplacé par un vrai disque peint de 9 px — taille
impaire, comme la hauteur d'une ligne, sans quoi il reste un pixel trop haut.
Écart mesuré : 0 px sur les trois cadres.

**Puis.** Liseré gris retiré : le style de la carte visait « tout QFrame » et
descendait donc sur ses étiquettes, un QLabel étant un QFrame. Il vise
maintenant la carte par son nom (`QFrame#carteBilan`) ; les étiquettes, qui
tiraient de lui leur fond blanc, sont passées en fond transparent.

**Enfin.** Même correction aux quatre autres cadres du Bilan : les tuiles du
haut (`QFrame#tuileKpi`, création et recoloration) et les deux bandeaux
(`#bandeauCarte`, `#bandeauMois`). Chaque étiquette y répétait la bordure et,
sur les tuiles, le trait coloré de 3 px du haut. Une règle
`… QWidget { background: transparent }` accompagne chaque cadre : sans elle,
les étiquettes et les mini-blocs peignent le gris de la palette là où ils
prenaient auparavant le fond du cadre.

**Et.** Le bloc « Reste pour la carte » du bandeau Encours carte est supprimé.
André : « c'est faux, puisque si à la fin du mois je suis en négatif il ne reste
rien pour n'importe quelle dépense ». Le chiffre était plafonné à 0,00 € et,
aligné avec trois autres, se lisait comme un budget encore disponible. Le
calcul (`_reste_du_mois`) reste : il alimente la phrase du détail — « Solde
prévu fin de mois … moins … déjà passés à la carte — il MANQUE … » — et le
verdict du mois précédent. Notice réécrite, et les onze assertions qui
visaient le bloc portent désormais sur cette phrase.

**Exe.** Reconstruit et installé. Étapes 2 et 3 du `.bat` rejouées à la main
(`outils/version_exe.py` puis PyInstaller, chemins absolus), puis mise à jour
de `F:\budget-app\Pecule` : `Pecule.exe` copié et `_internal\` en robocopy
/MIR. `comptes.db` inchangée (2 101 248 octets, même horodatage) et les dix
sauvegardes en place. Contrôlé en lançant l'application : titre « Pécule —
v1.30.7 — Compte courant », bandeau carte à trois blocs, cadres du bas alignés
et sans liseré.

**Reste.** `APP_VERSION` est toujours 1.30.7 : l'exe installé contient donc
plus que la 1.30.7, et aucune entrée de version n'a été écrite dans
`constants.py`. À faire si l'on publie.

---

## 07-09-2026 — L'onglet Catégories dit à quelle date il compte (1.30.7)

**Fait.** Une ligne sous le tableau nomme la date utilisée. En date de valeur
et sur un compte à débit différé, elle prévient que l'onglet Budget, qui compte
à la date d'achat, affiche d'autres totaux — et pourquoi. En date d'opération,
elle dit simplement que les deux onglets comptent pareil. La détection du débit
différé (`carte_a_debit_differe`) quitte le Bilan pour `utils.py` : deux écrans
s'en servent maintenant. Test ajouté, notice complétée, 276 tests.

**Pourquoi.** Le point resté ouvert depuis la 1.30.2 : pour septembre, l'onglet
Catégories affichait une dépense en Shopping quand le Budget n'en comptait aucune.
Aucun des deux n'a tort — l'un dit ce qui est sorti du compte, l'autre ce qui a
été dépensé — mais rien ne l'expliquait. Trois sorties étaient possibles ;
André a choisi de garder les deux logiques et de les écrire, plutôt que
d'aligner Catégories (ce qui l'aurait éloigné du Bilan) ou de changer de mode
de date (ce qui fausserait la lecture du solde).

**Reste.** Rien sur ce point. Toujours ouvert : la publication — dernier tag
`v1.23.2`, alors que le code et l'exe installé sont en 1.30.7.

---

## 07-09-2026 — Le Bilan tout entier suit le mois choisi (1.30.2 → 1.30.6)

**Fait.** Cinq pas, partis d'un constat d'André sur le bandeau des budgets
dépassés.

- **1.30.2** — l'onglet **Budget** et son bandeau d'alerte comptent les
  dépenses à la **date d'achat**, sans plus suivre le sélecteur « Date ».
- **1.30.3** — le bandeau **« Budget dépassé »** suit la période : « Budget
  dépassé en août 2026 », « Tout près du budget ».
- **1.30.4** — les deux derniers bandeaux calés sur le mois courant, le
  **verdict** et le bandeau vert **« Ce mois-ci »**, suivent à leur tour. Un
  mois clos se raconte au passé (« a fini le mois à… », « ce qui est passé »,
  tuiles « Débité » / « Encaissé »), un mois à venir annonce ce qui est prévu.
  Deux méthodes ajoutées : `_mouvements_du_mois()` et `_creux_du_mois()`.
- **1.30.5** — la tuile **« Mouvement du mois »** s'appelle « Mouvement de
  l'année » ou « Mouvement — toutes périodes » selon la période.
- **1.30.6** — **« Pointé sur la période »** devient **« Mouvement pointé »**,
  la période passant dans son sous-titre.

**Pourquoi.** « Dans le bandeau budget dépassé, la plupart sont des dépenses
carte du mois d'avant » : vérifié, sur les cinq catégories annoncées dépassées
le 07-09, **une seule l'était** (Banque et assurances, des prélèvements).
Restaurants & Sorties affichait 147 % pour un mois sans un seul restaurant —
c'était le lot de la carte d'août, débité le 4. Un budget répond à « qu'ai-je
dépensé ? », pas à « qu'a prélevé la banque ? ». Puis, de fil en aiguille : si
le Budget suit la période, tout le Bilan doit la suivre, sinon il dit deux
choses à la fois sans le signaler.

**Contrôles.** Le solde de fin de mois sort du même calcul pour les quatre
bandeaux : ils ne peuvent pas se contredire. Vérifié sur la vraie base — pour
août, solde de fin juillet, moins les débits et le lot carte, plus les
encaissements, redonne au centime le solde affiché. 275 tests, six tests
ajoutés dont deux reproduisant le défaut avant correction. Exe reconstruit et
installé à chaque version (`Pecule.exe.avant-1.30.x` conservés, `comptes.db`
jamais touchée).

**Reste.** L'onglet **Catégories** suit toujours le sélecteur « Date » : en
date de valeur, il attribue un achat d'août à septembre et peut donc
contredire le Budget — à trancher. **Rien n'est publié** : le dernier tag reste
`v1.23.2`, et Scoop, README, `Lisez-moi.txt` et la vitrine annoncent toujours
cette version-là.

---

## 07-09-2026 — « Reste pour la carte » ne descend plus sous zéro (1.30.1)

**Fait.** Le chiffre pouvait afficher un montant **négatif** quand le mois se
terminait déjà dans le rouge. Il est désormais borné à **0,00 €**, en rouge.

**Pourquoi.** Remarque d'André : « comme à la fin du mois le prévisionnel est
négatif, pour les achats carte il reste 0 € ». Il a raison — « ce qui reste »
répond à « combien puis-je encore dépenser ? », et la réponse est *rien*, pas
*moins tant*. Le montant qui **manque** est une autre question, et il était
déjà dit dans le détail à droite du bandeau : rien n'est perdu.

**Reste.** Rien. Notice et journal de version à jour, 269 tests.

---

## 07-09-2026 — Le bandeau Encours dit ce qui reste vraiment (1.30.0)

> Les montants de ce journal sont volontairement absents ou donnés en exemple :
> le dépôt est public, et les chiffres d'un compte réel n'y ont pas leur place.
> Le détail chiffré des séances vit dans un journal privé, hors dépôt.

**Fait.** Le bandeau Encours carte du Bilan a été repris en plusieurs temps
dans la même séance.

*D'abord :* un chiffre « disponible », le bandeau qui suit la période choisie,
le verdict du mois écoulé, et une estimation de fin de mois à partir du 10.

*Puis la correction de fond.* Le disponible se comparait au **plafond fixe**
saisi dans les Paramètres (1.28.0) et pouvait annoncer qu'il restait de la
marge pendant que le bandeau juste en dessous prévoyait un solde **négatif** en
fin de mois. Les deux se contredisaient.

**Ce qui a changé.** Le chiffre s'appelle **« Reste pour la carte »** et vaut :
*solde du compte à la fin du mois, une fois tout payé* **moins** *les achats
déjà engagés sur la carte*. Pour le mois en cours, ce solde est celui du
bandeau « Ce mois-ci » — les deux ne peuvent donc plus se contredire. Pour un
mois clos, c'est le solde réellement constaté au dernier jour.

**Le plafond est retiré**, du bandeau comme des Paramètres. La valeur reste
dans la table `settings`, simplement inutilisée : aucune donnée n'est effacée.

**Deux lectures ont été chiffrées avant de trancher** : partir du **compte**
(report des mois précédents compris) ou juger le **mois seul** (entrées moins
sorties hors lot carte). La première a été retenue — la seule qui ne puisse pas
contredire le bandeau voisin, puisqu'elle en part.

**Puis le jour du découvert.** Après un tour d'horizon critique de l'écran
Bilan (cinq points pour, cinq contre, puis cinq améliorations classées), une
ligne annonce désormais **le jour** où le compte passera sous zéro, l'opération
qui fait basculer et le point le plus bas. Un total de fin de mois ne dit pas
QUAND on plonge, or le creux vient souvent du **calendrier** : le lot carte est
prélevé le 4-5 quand les pensions arrivent le 7 et le 9. Un mois peut finir à
l'équilibre en étant passé dans le rouge au milieu.

**Horizon de 45 jours**, pas la fin du mois : il faut voir le prélèvement carte
du 4 du mois suivant **et** la remontée derrière. Le calcul réutilise
`_lignes_a_venir` (opérations enregistrées + échéances du Prévisionnel non
couvertes), cumule dans l'ordre des dates, retient le premier jour négatif et
le point le plus bas. Il ne compte que le **connu** : les achats à venir
creuseront le trou d'autant.

**Cartes SANS débit différé.** Défaut reproduit par un test avant d'être
corrigé : sur un compte à débit immédiat, le bandeau s'affichait avec trois
zéros et **retranchait les achats une seconde fois** du solde de fin de mois,
alors qu'ils en étaient déjà sortis. Il s'efface désormais entièrement — le
« Solde au … » du bandeau vert répond déjà à la question. Reconnu **sans
réglage**, à la trace laissée dans les données : une opération carte dont la
date de valeur dépasse la date d'achat. Un réglage aurait obligé l'utilisateur
à savoir ce qu'est un débit différé avant de s'en servir.

**La saisie manuelle imposait le différé elle aussi** : tout achat par carte en
débit voyait sa date de valeur reportée au 4 du mois suivant. Corrigé, avec la
même détection — l'opération en cours de modification comptant elle-même, pour
que corriger le type d'un achat déjà différé lui rende sa date. **Les imports,
eux, étaient déjà justes** : l'OFX n'applique le différé qu'à un relevé de
carte séparé, le CSV suit la date de valeur du relevé.

**Le Bilan défile maintenant.** Sa hauteur minimale imposait **1 087 px** à la
fenêtre — 986 pour lui seul — et montait à chaque bandeau ; en dessous, Qt
comprimait et les libellés des panneaux du bas se chevauchaient. Un
`QScrollArea` autour de son contenu : la fenêtre descend désormais à **811 px**
sans rien écraser, et les ajouts futurs ne la feront plus monter.

**Un verdict en tête.** La ligne du découvert ouvre par le résultat du mois :
où le compte finit, à partir de quand il est négatif, l'opération qui fait
basculer, le point le plus bas. Vert quand le compte tient. Il parle toujours
du mois **en cours**, même en consultant un mois passé : c'est un verdict pour
agir. En contrepartie, **le bandeau « Ce qui est prévu » (15 jours) est
retiré** : son « solde à quinze jours » était un jalon arbitraire là où le
verdict donne le **pire** moment. Ses deux apports uniques — les trois
prochaines échéances nommées et les opérations carte en cours — sont repris
dans le bandeau « Ce mois-ci », qui reste seul.

**Le graphique montre douze mois.** Il suivait la période affichée et ne
dessinait qu'**une seule barre** sur un mois — un quart de l'écran pour un
chiffre donné six fois ailleurs. La période **déplace** désormais la fenêtre au
lieu de la réduire (un mois → les douze qui s'achèvent sur lui ; une année →
ses douze mois ; toutes périodes → les douze derniers), avec repli sur les
derniers mois connus si la fenêtre choisie est vide.

**Six tuiles ramenées à quatre.** « Revenus » et « Dépenses » répétaient le
« Mouvement net », dont ils sont les deux moitiés : trois cases pour deux
informations. Ils passent en sous-titre de la tuile devenue **« Mouvement du
mois »**. Et **« Solde pointé » n'était pas un solde** : c'est la somme des
opérations pointées **de la période affichée**, donc un mouvement. À une valeur
voisine du solde réel juste à côté, les deux se confondaient — la tuile
s'appelle maintenant **« Pointé sur la période »**.

**Lisibilité des textes gris.** Les sous-titres des tuiles étaient en **#999
sur blanc**, soit un contraste de **2,8 pour 1** là où le minimum lisible est
4,5. Ils passent en **#555** (7,5:1) et de 8 à 9 points. Même correction pour
les pourcentages des listes du Bilan, pour la **date de valeur** de la liste
des opérations (presque illisible alors qu'elle sert au rapprochement), pour
les **lignes pointées** — qui restent plus claires que le texte normal, comme
le veut le signal « déjà vérifiée », mais lisibles — et pour les assistants.

**Trois pièges rencontrés.**

- **Rendu hors écran** : les captures montraient un graphique **vide**.
  `QChart.SeriesAnimations` part de zéro et le rendu arrivait avant la fin de
  l'animation ; les valeurs des `QBarSet`, elles, étaient justes. Même piège
  pour une ligne du bandeau, invisible parce que le script rendait la fenêtre
  **sans `show()`** — le layout n'était pas encore appliqué.
- **Étiquettes d'axe** : sur douze colonnes, « Oct 25 » ne tient pas et Qt
  tronque en « Oc… ». **Réduire la police n'y change rien**, le découpage se
  faisant à la largeur de la colonne. Les bornes sont passées dans le **titre**
  du cadre, où elles ont toute la place.
- **Largeur des blocs** : le repli des libellés (`setWordWrap`) ramène la
  largeur minimale de la fenêtre, mais rétrécit les blocs au point de couper
  les montants — d'où un `setMinimumWidth` sur les valeurs.

**Vérifié.** 269 tests, dont une trentaine de neufs. Les tests du bandeau ont
été entièrement réécrits sur la nouvelle base de calcul, et ceux qui portaient
sur la fenêtre des 15 jours reportés sur celle du mois, **date figée** — leurs
échéances relatives auraient débordé du mois en fin de mois.

**Reste.** Rien n'est publié : ni release, ni tag, ni manifeste Scoop, et les
fichiers qui s'adressent au visiteur restent sur la version publiée.

---

## 07-09-2026 — Le sélecteur de période coupé en deux (1.29.0)

**Fait.** La barre du haut affiche désormais **‹ [année] [mois] ›** au lieu
d'une seule liste. Le menu de gauche porte « Toutes périodes » et les années,
celui de droite les mois de l'année choisie ; deux flèches reculent ou avancent
d'un cran à échelle constante (un mois reste un mois, une année une année) et
se grisent en bout de course. Le menu des mois se grise sur « Toutes
périodes », qui est à cheval sur toutes les années. Changer d'année garde le
mois affiché s'il existe là-bas, pour comparer un même mois d'une année sur
l'autre.

C'est **le sélecteur de pv-dashboard et de Recharges VE**, tous deux refaits le
même jour : les trois applications se manœuvrent maintenant pareil.

**Pourquoi.** L'ancienne liste rangeait les mois en retrait sous leur année, et
ne dépliait que l'année en cours pour ne pas devenir interminable : atteindre
un mois d'une année passée demandait de choisir l'année, puis de rouvrir la
liste et d'y viser la bonne ligne. Surtout, le geste le plus fréquent — « et le
mois d'avant ? » — tient maintenant en un clic. Coupée en deux, la liste ne
s'allongera plus : le menu des années gagne une entrée par an, celui des mois
n'en gagnera jamais.

**Ce qui n'a pas bougé.** Les valeurs internes (`all`, `2026`, `2026-09`) sont
inchangées : **aucune vue n'a été touchée**, elles filtrent exactement comme
avant. Le mode « Date » et la case « Voir les archives » restent à leur place,
et l'ouverture sur le mois en cours fonctionne comme avant, repli sur « Toutes
périodes » compris quand le mois en cours ne porte encore aucune opération.

**Un choix à noter.** Le mois en cours est **toujours proposé** dans le menu,
même vide — sinon on ne pourrait pas y aller — alors qu'on n'**ouvre** pas
dessus s'il est vide. Proposer et ouvrir sont deux questions distinctes.

**Où.** Cinq fonctions de calcul ajoutées à `utils.py` (`annees_disponibles`,
`mois_disponibles`, `annee_de_periode`, `periode_voisine`, `nom_mois_fr`),
pures et testées à part de l'écran ; `PeriodBar` réécrit dans `ui/widgets.py` ;
section 4 de la Notice remise d'accord avec l'écran. `list_periods` reste comme
liste de référence de ce qui est sélectionnable. 11 tests neufs.

**Vérifié.** Fenêtre rendue hors écran sur une **copie** d'une base réelle :
ouverture sur le mois en cours, flèche gauche vers le mois précédent, passage à
l'année précédente en gardant le mois, « Toutes périodes » qui grise le menu
des mois et les flèches. Balayage de toutes les périodes de toutes les années
sans une erreur. Largeur minimale de la fenêtre **inchangée à 1 082 px**.

---

## 05-09-2026 — Le plafond d'encours carte s'affiche en rouge (1.28.0)

**Fait.** Nouveau réglage **« Plafond d'encours carte »** dans Paramètres : le
montant que l'encours de la carte ne devrait pas dépasser sur un mois. Quand le
**« Total des achats à débiter »** du bandeau Encours du Bilan le dépasse, le
chiffre passe en **rouge** et le détail annonce de combien ; en dessous du
plafond, il annonce ce qu'il reste.

Trois fichiers touchés : `SettingsDialog` (nouveau champ), `action_settings` de
`main_window` (lecture/écriture), et `_refresh_cb_banner` de `bilan.py`
(couleur + ligne de détail). Zéro = pas de plafond, et le bandeau reste
exactement comme avant. Le réglage est commun à tous les comptes et vit dans la
table `settings` : aucune modification de la structure de la base.

**Reste.** *(Ajouté le 07-09-2026 : ce plafond a été retiré en 1.30.0. Un
repère fixe pouvait annoncer qu'il restait de la marge pendant que le bandeau
voisin prévoyait un solde négatif en fin de mois ; le calcul part désormais des
mouvements réels. La valeur reste dans la base, inutilisée.)*

---

## 05-09-2026 — Ce que peut peser l'encours carte : une analyse hors dépôt

**Fait.** Calcul, à partir d'une base réelle, du montant maximum d'encours
carte compatible avec un mois à l'équilibre. Deux lectures selon ce qu'on met
en face des recettes garanties : les charges récurrentes « nues » de la table
`recurring`, ou les charges réellement passées sur un mois complet et sans
exceptionnel. L'écart entre les deux tient aux **factures variables**, qui
peuvent doubler ou décupler d'un mois sur l'autre.

**Ce qu'on en retient pour le logiciel** — le reste étant propre à un compte
donné, et consigné hors du dépôt :

- **Un plafond met à l'équilibre, pas en remboursement.** Le solde cesse de se
  dégrader mais ne remonte pas seul ; ce qui reconstitue un matelas, ce sont
  les recettes exceptionnelles.
- **Le creux de début de mois est un problème de calendrier, pas de niveau** :
  le lot carte est prélevé le 4-5, alors que les pensions n'arrivent que le 7
  et le 9. C'est ce constat qui a fait naître, le 07-09, la ligne « quand le
  compte passe sous zéro ».
- **Une projection linéaire de fin de mois est trompeuse** quand une grosse
  dépense tombe en début de mois : elle peut annoncer un encours cinq fois
  supérieur au réel. D'où le seuil du 10 du mois avant d'oser une tendance.
- **Le mois où l'on dépense n'est pas celui où l'on paie** : juger un mois sur
  son propre encours, jamais sur son solde.

---

## 04-09-2026 — Relevé du 1er au 4 septembre : concordance vérifiée, deux dates recalées

**Fait.** André avait déjà importé le relevé du compte courant (6 opérations) et
mis le classeur à jour avant la séance ; le travail a donc été de **vérifier**, puis
de corriger trois détails.

* **Contrôle croisé à zéro centime près** : banque (copie d'écran de l'espace
  client), Pécule et classeur donnent tous le même solde au 04-09, et le même
  encours carte sur les mêmes quatre achats. Le lot carte prélevé le 04-09
  (26 opérations) égale exactement la ligne « CUMUL DES DEBITS DIFFERES » du
  relevé — qui n'a donc pas à être importée telle quelle.
* **Récurrence d'une assurance auto : jour 5 → 4.** L'échéancier de
  l'assureur fixe le prélèvement au 4 ; la récurrence créée le matin même
  portait le 5, parce que celui d'août était tombé le 5.
* **Échéance d'une autre assurance recalée du 05 au 07.** Le 5 est un
  samedi et la banque l'annonce au lundi 7 dans son onglet « À venir ».
* **Classeur, feuille Septembre : un montant corrigé de quatre centimes** (par
  André). C'était une saisie d'avance recopiée de mars, seul mois où ce
  montant a existé.

**Pourquoi.** Recaler une échéance décalée par un week-end **avant** l'import est
la seule façon d'éviter un doublon : une fois la ligne pointée à la main, aucune
des clés de rapprochement ne correspond plus. Et un écart de quatre centimes dans
le classeur ne se voit pas tant que la ligne n'a pas de date, mais fausse le mois
dès qu'on la pointe.

**Deux fausses pistes écartées.** L'assurance auto portait un `0` (« en attente »)
dans la colonne Pointage du CSV alors qu'elle était pointée des deux côtés : la
copie d'écran de la banque, solde à l'appui, montre qu'elle est bien
débitée — c'est le fichier qui retardait. Et l'échéancier de l'assureur annonce
un prélèvement en juillet jamais effectué : ce document date du 24-05 et
l'assureur a revu son plan depuis. Rien à rattraper.

**Reste.** Rien d'ouvert. Pas de date de fin posée sur la récurrence auto
volontairement : le contrat se reconduit au 28-05-2027, seul le montant sera
révisé — l'arrêter ferait disparaître une charge réelle du prévisionnel.

---

## 04-09-2026 (suite) — Masquer les catégories qu'on n'utilise pas (1.27.0)

**Fait.** Les 17 catégories livrées d'origine étaient proposées à chaque saisie, sans
moyen de les retirer : qui n'a ni animaux, ni enfants, ni épargne les voyait quand même.
Un bouton « Catégories proposées… », sous la liste de l'onglet Catégories, ouvre une
fenêtre à cocher. Masquer n'efface **rien** — ni catégorie, ni opération : c'est un filtre
d'affichage, réversible en recochant la case.

**Pourquoi.** Question d'André après avoir vérifié ce que reçoit un nouvel utilisateur :
17 catégories, **aucune sous-catégorie** (elles se créent au fil de l'eau), aucune règle
personnelle, et 12 règles intégrées qui reconnaissent les enseignes françaises via le
bouton « Harmoniser » — lequel **propose** sans jamais décider. Tout est modifiable, les
listes déroulantes étant éditables ; la seule limite était justement ces 17 entrées
indéboulonnables.

**Les deux garde-fous, et pourquoi ils sont à la LECTURE.** Ils sont appliqués dans
`categories_proposees()` plutôt qu'au moment de masquer, pour que la liste se répare
d'elle-même :

* une catégorie portée par **au moins une opération** reste proposée même si elle figure
  parmi les masquées. Sans cela, cette opération ne pourrait plus être reclassée sous son
  propre libellé — et un import ultérieur ressusciterait une catégorie devenue invisible ;
* `Non classé` et `Transaction exclue` ne sont jamais masquables : la première accueille
  tout ce qui arrive d'un relevé sans être reconnu, la seconde sort une opération du calcul
  du solde (cf. les deux pièges du solde).

**Un piège évité.** Les trois dialogues de saisie faisaient
`sorted(set((categories or []) + CATEGORIES_DEFAUT))` : ils **rajoutaient** les 17 d'origine
à la liste reçue. Masquer n'aurait donc rien changé pour eux. Les huit endroits qui
construisent une liste de catégories passent désormais par `categories_proposees()`.

Le réglage est **commun à tous les comptes**, comme les catégories : vérifié que la table
`settings` n'est pas rattachée à un compte, contrairement au solde et à la date de départ.

**Vérifié.** Cinq tests écrits d'abord et vus échouer, puis le code — 232 tests au vert.
La fenêtre a été construite hors écran avec une vraie base : « Alimentation », portant une
opération, ressort verrouillée avec la mention « utilisée par 1 opération(s) », et les deux
catégories structurelles avec « nécessaire au fonctionnement ». Décocher deux catégories
les retire bien des propositions (15 au lieu de 17). L'onglet et l'application entière ont
été rendus à l'écran pour contrôler la place du bouton.

**Puis la francisation des boutons, demandée dans la foulée.** L'application est
entièrement en français mais ses boîtes de dialogue affichaient « Cancel », « Yes », « No » :
ces libellés ne viennent pas du code du projet, **c'est Qt qui les fabrique**.

Solution retenue : charger les traductions que **Qt livre lui-même**
(`qtbase_fr.qm`, fourni avec PySide6) plutôt que de renommer les boutons un par un. Le
renommage manuel aurait laissé de côté les questions Oui/Non, les fenêtres de choix de
fichier, et tout dialogue ajouté plus tard. Résultat vérifié sur une boîte réunissant huit
boutons standard : « Annuler », « Oui », « Non », « Enregistrer », « Fermer »,
« Appliquer », « Aide ».

Deux précautions qui comptent :
* le traducteur est rangé **sur l'objet application** pour rester vivant — ramassé par le
  garbage collector, il cesserait silencieusement de traduire, et le défaut serait
  déroutant à diagnostiquer ;
* trois chemins sont essayés, dont le dossier livré avec PySide6. **Vérifié dans l'exe déjà
  construit** que PyInstaller le recopie bien dans `_internal/PySide6/translations/` : la
  traduction vaudra donc aussi une fois l'application gelée. Si aucun chemin ne répond,
  l'application démarre quand même — quelques mots en anglais valent mieux qu'un refus de
  démarrer.

**Exe reconstruit et installé** en 1.27.0, pour qu'André profite tout de suite des deux
ajouts sans attendre une publication. Étapes 2 et 3 du `.bat` rejouées à la main, comme la
veille. Contrôles : empreinte identique entre `dist/` et l'installation, titre de la fenêtre
« Pécule — v1.27.0 — Compte courant », `comptes.db` inchangée au bit près (2 101 248 octets),
intégrité ok, 6 181 opérations et 33 récurrences intactes. Vérifié aussi que
`_internal/PySide6/translations/qtbase_fr.qm` est bien présent dans l'installation : sans ce
fichier, la francisation des boutons ne vaudrait qu'en développement. Ancien exécutable
conservé sous `Pecule.exe.avant-1.27.0`.

**Reste.** Version **1.27.0** installée localement mais **non publiée** : le site, Scoop et
la release restent en 1.26.0. À la publication :
relancer `outils/captures_promo.py` (le bouton est visible sur la capture de l'onglet
Catégories) et suivre la marche habituelle. Détail sans gravité relevé au passage : les
boutons des fenêtres affichent « OK / Cancel », Qt n'étant pas traduit — c'est le cas dans
**toute** l'application depuis toujours, pas une nouveauté de cette fenêtre.

---

## 04-09-2026 — Fiche Gratilog validée, et une seconde demande pour la description

**Fait.** Gratilog a mis la fiche à jour. Contrôle champ par champ : titre et version en
**1.26.0**, et surtout le **lien de téléchargement** suivi jusqu'au bout — il mène bien à
l'archive `v1.26.0`, 53 843 997 octets, celle publiée la veille. La phrase devenue fausse
(« ne gère qu'un compte courant ») a disparu, et l'administratrice a **ajouté d'elle-même**
un bloc « Changements » renvoyant à la page de release.

Mais **les trois nouveautés n'avaient pas été reprises** dans la description : ni le
multicompte, ni l'import OFX, ni l'archivage — celles-là mêmes que le titre annonce. La
taille du fichier était restée celle de la version précédente. Une seconde demande de
modification a donc été déposée, portant **uniquement** sur ces quatre points.

**Pourquoi.** Une fiche qui annonce la 1.26.0 sans dire ce qu'elle apporte laisse le
visiteur ignorer que le logiciel gère désormais plusieurs comptes — c'est justement la
demande d'un lecteur du forum en août.

**Point de méthode.** La seconde demande repart de la valeur **actuelle** du champ, celle
que l'administratrice a laissée, pour y insérer trois phrases — et non de ma propre
rédaction, qui aurait écrasé son travail, bloc « Changements » compris. Les trois ancres de
remplacement ont été vérifiées une à une avant d'écrire, et la présence du drapeau, du bloc
« Changements » et de la **loupe** contrôlée après coup : cette dernière ligne, invisible
dans le rendu, porte le lien vers la capture d'écran et se perd au moindre copier-coller
approximatif.

**Reste.** Attendre cette seconde validation. À faire alors : relire la fiche **champ par
champ**, la première fois ayant montré qu'une validation ne reprend pas nécessairement tout.
Bon signe au passage : le compteur de téléchargements de la fiche est passé de 64 à **87**
en une journée.

---

## 03-09-2026 (captures) — Les images de la vitrine refaites pour la 1.26.0

**Fait.** Les quatre captures de `docs/media/` dataient du 9 août : elles montraient
l'interface d'avant le multicomptes, l'archivage et l'import OFX — menu de gauche encore
en colonne uniforme, sans « Mes comptes » ni « Archiver », bouton « Importer CSV » au lieu
d'« Importer un relevé ». Refaites avec `outils/captures_promo.py`, qui invente ses
données dans une base temporaire : aucune opération réelle n'y figure jamais.

**Hauteur de capture portée de 913 à 1080.** À l'ancienne valeur, la légende du graphique
d'évolution (« Revenus / Dépenses ») se retrouvait **coupée** en bas de l'image. Vérifié
que l'application n'y est pour rien en rendant la même vue à deux hauteurs : à 1200 px la
légende revient entière. C'est le contenu qui a grandi — le menu de gauche porte désormais
ses titres de sections, et les bandeaux d'information du Bilan tiennent plus de place.

**Pourquoi.** Ces images sont la première chose que voit un visiteur, et `promo_1_bilan`
sert aussi d'image de partage (`og:image`) et de vignette agrandissable sur la fiche
Gratilog. Montrer une interface qui n'existe plus dessert la version qu'on vient de
publier. La fiche Gratilog pointe vers l'URL de la vitrine : elle se met donc à jour
d'elle-même, sans rien à redéposer.

Contrôle après publication : la page sert bien la nouvelle image (`Content-Length` égal à
la taille du fichier commité).

**La couverture refaite dans la foulée.** `docs/media/promo_cover_630x500.png` portait
encore « Comptes et Budget », l'ancien nom, près d'un mois après le renommage — et un sac
d'argent frappé d'un **dollar**, alors que le logiciel ne connaît que l'euro. Personne ne
l'avait vue : elle n'est référencée nulle part, vestige de la couverture itch.io,
plateforme abandonnée en août.

Elle est désormais **fabriquée par `outils/couverture.py`** au lieu d'être composée à la
main, et reprend le logo du projet (le sac frappé d'un €). C'est la vraie leçon de
l'épisode : **un fichier qu'on ne sait pas refabriquer vieillit en silence**. Les quatre
captures, elles, avaient leur script — c'est pour cela qu'il a suffi de le relancer.

**Puis la couverture est devenue l'image de partage.** `og:image` pointait jusqu'ici vers
la **capture du tableau de bord**. Réduite à la vignette qu'affichent les messageries, les
réseaux et les forums, une capture de 1668 pixels de large devient une grille de chiffres
illisible — et le nom du logiciel n'y apparaît nulle part. C'est le rôle d'une couverture,
pas d'une capture.

Une variante **1200 x 630** a donc été ajoutée, dans le rapport 1,91:1 que ces sites
attendent : avec un autre, l'image est recadrée sur les côtés ou rétrogradée en petite
vignette carrée. `og:image:width` et `og:image:height` sont déclarées, ce qui évite aux
sites de deviner. Le 630 x 500 est inchangé et `outils/couverture.py` produit les deux à
partir de la même composition.

Détail de composition : sur l'image large, le bloc est posé **un peu au-dessus du centre
géométrique**. L'œil place le milieu plus haut qu'il n'est ; centré à la règle, l'ensemble
paraissait tomber — 74 pixels de marge en haut contre 152 en bas au premier essai.

Contrôlé après publication : la page déclare bien la nouvelle image et celle-ci répond en
200. Ce qui n'a **pas** été retenu : une bannière en tête du README, qui repousserait la
description sous la ligne de flottaison alors que trois badges et trois appels à l'action
occupent déjà le haut.

**Défaut vu par André, et confirmé par le calcul : le haut du sac disparaissait.** Le lien
du sac, dans le logo, est un `#2d4fb3` ; le haut du dégradé était un `#2B4EAE`. Rapport de
contraste : **1,03** — la même couleur, à un cheveu près. Le nœud se fondait dans le fond
et le logo paraissait amputé.

Les couleurs du logo ont été **mesurées** (comptage des pixels opaques) plutôt que
supposées, et le contraste calculé sur plusieurs fonds candidats avant d'en retenir un.
Le fond passe à un bleu marine profond (`#0F2050` → `#0A1740`) : le lien du sac remonte à
2,15 puis 2,38, et le texte blanc ressort mieux.

Recolorer le logo était l'autre voie ; elle a été écartée parce que **le € est de la même
couleur que le lien** et doit, lui, rester foncé pour se lire sur la panse claire. Un
remplacement de couleur les aurait touchés tous les deux.

**Défaut vu par André : le multicompte n'apparaissait toujours pas.** Les captures refaites
portaient bien le bouton « Mes comptes », mais rien n'y **montrait** la fonction. La cause
est dans `main_window._fill_comptes` : le sélecteur de comptes reste caché tant qu'il n'y
en a qu'un seul, et le titre de la fenêtre ne porte alors aucun nom de compte. La base de
démonstration n'ayant qu'un compte, la vitrine annonçait une nouveauté qu'aucune image
n'illustrait.

La base de démonstration ouvre désormais un **« Livret A »** à côté du compte courant,
alimenté de 150 € par mois. Le sélecteur apparaît, et le choix montre au passage que chaque
compte garde son propre solde de départ. Les captures restent prises sur le compte courant
(`set_compte_courant` y ramène après la création) : aucun de ses chiffres ne bouge, ce qui
a été vérifié en comparant les deux séries.

**Leçon.** Une capture ne prouve une fonction que si le jeu de données la déclenche. Le
bouton dans le menu ne suffisait pas : il fallait deux comptes pour que l'interface montre
qu'elle en gère plusieurs. À vérifier de la même façon pour toute fonction qui ne s'affiche
que sous condition.

**Puis André a demandé de regarder les trois autres captures — à raison.** Le sélecteur y
était bien, mais le passage à 1080 px, décidé pour la légende du Bilan, avait **agrandi
d'autant le vide** sous leurs tableaux : la capture du Budget montrait huit lignes dans une
fenêtre aux deux tiers vide. Corriger un défaut sur une vue en avait créé un sur trois
autres, faute de les avoir regardées après coup.

Le script utilise désormais **une hauteur par onglet** : 1080 px pour le Bilan, 984 pour les
autres — la hauteur minimale de la fenêtre, sous laquelle Qt refuse de descendre. Le vide
qui subsiste sur le Budget est **structurel** et non corrigeable : le menu de gauche
descend plus bas que le tableau, et c'est exactement ce que voit l'utilisateur.

**Deuxième leçon, plus large :** après un réglage qui vaut pour tout le lot, revoir **tout
le lot**, pas seulement la vue qui avait motivé le réglage.

**Contrôle du site, à la demande d'André.** Les six images ont été retéléchargées depuis
l'adresse publique : empreintes **identiques au bit près** aux fichiers du dépôt. Les six
images référencées par la page répondent 200. Et les dimensions réellement chargées par le
navigateur ont été relevées — 1668 × 1080 pour le Bilan, 1668 × 984 pour les trois autres :
ce sont les nouvelles, l'ancienne capture du Bilan faisait 1700 × 984. Un cache qui aurait
servi l'ancienne se serait vu immédiatement.

**Enfin, le cache de Facebook a été vidé pour la page.** Facebook garde l'aperçu d'une
adresse pendant des semaines : sans cela, il aurait continué de montrer l'ancienne image de
partage — la capture du tableau de bord — malgré le changement. Passage par le Débogueur de
partage (`developers.facebook.com/tools/debug/`), bouton « Re-collecter » : « Dernière
analyse » repasse à deux secondes, et Facebook a bien retenu `promo_share_1200x630.png`.

Deux avertissements y sont **sans gravité** et ne doivent pas inquiéter : l'alerte
« il manque `fb:app_id` » ne concerne que les statistiques Facebook, pas l'affichage de
l'aperçu ; et le « code de réponse 206 » est une particularité de GitHub Pages, acceptée
sans problème.

Le lien à partager est celui de la **vitrine**, pas celui de GitHub, qui imposerait son
propre habillage.

**La publication a été faite dans la foulée**, et son texte remplacé : André avait d'abord
laissé l'adresse nue en guise de message. Une adresse seule n'explique pas pourquoi on
partage — trois courts paragraphes à la place (la version, les trois nouveautés, les
garanties : gratuit, français, open source, données locales). L'aperçu reste attaché quand
on modifie le texte : il n'y a rien à craindre de ce côté.

À savoir pour la prochaine fois : **la page « Statistiques de la publication » ne permet
pas de modifier quoi que ce soit** — c'est là qu'André s'était arrêté. Il faut ouvrir la
publication sur le profil, menu « ⋯ » → « Modifier la publication ».

**Reste.** Rien d'ouvert sur les images. Une idée en réserve : une signature illustrée sur
le forum Gratilog, visible sous chaque message — à condition que le site l'autorise, ce qui
n'a pas été vérifié.

---

## 03-09-2026 (Gratilog) — La fiche et le fil mis à jour pour la 1.26.0

**Fait.** Deux gestes sur Gratilog, seul annuaire encore vivant où Pécule est référencé.
La **fiche du catalogue** : demande de modification déposée (titre, version, adresse de
l'archive, taille en octets, description). La fiche reste affichée en 1.23.2 tant que
l'administratrice ne l'a pas validée — c'est le fonctionnement normal. Le **fil du forum** :
une réponse dans le sujet existant plutôt que dans la rubrique « Mises à jour », parce que
c'est là que suivent ceux qui avaient commenté en août.

**Pourquoi.** La description de la fiche ne se contentait pas d'être périmée sur le numéro :
elle affirmait encore « Le logiciel ne gère qu'un compte courant », faux depuis la 1.24.0.
Une fiche fausse sur le fond est plus gênante qu'un numéro en retard. Le message du forum
répond directement à un lecteur à qui il avait été répondu en août que le multicomptes ne
viendrait jamais — autant l'assumer.

**Le piège, évité de justesse.** La description se termine par une ligne BBCode qui
n'apparaît pas dans le rendu et qui porte la **loupe d'agrandissement de la capture
d'écran**. La réécrire sans la recopier l'aurait supprimée sans que rien ne le signale.
C'est la relecture de la *valeur précédente* renvoyée par le formulaire qui l'a montrée.
Même chose pour le drapeau en tête. À noter aussi : un champ annoncé « vide » par la
lecture de page ne l'était pas — l'adresse de l'ancienne archive s'y trouvait bien.

**Signature du forum ajoutée, en texte et non en image.** Aucune règle écrite n'encadre les
signatures sur Gratilog, mais **aucun membre n'y met d'image** — pas même la webmestre,
7 806 messages au compteur : ce sont des configurations matérielles ou des citations. Le
champ est d'ailleurs un simple textarea, sans la barre BBCode qu'ont les messages. Une
bannière du logiciel sous chaque message y aurait détonné et ressemblé à de l'affichage
publicitaire de la part de l'auteur. Deux lignes de texte à la place, dans le ton du site,
avec le lien vers la page de présentation.

L'option **« Toujours attacher ma signature » était sur Non** : sans elle, le champ ne sert
à rien. Passée sur Oui, et vérifié que la signature apparaît bien sous les messages — y
compris les anciens, XOOPS l'appliquant à l'affichage et non à l'enregistrement.

Méthode retenue pour ce genre de question : **quand aucune règle écrite n'existe, regarder
ce que font les membres les plus actifs, et le webmestre en premier.** L'usage tient lieu
de règle, et il était ici sans ambiguïté.

**Reste.** Attendre la validation de la fiche. Framalibre, en revanche, n'a rien à recevoir :
son formulaire crée une notice et n'en modifie aucune, et une notice n'y porte pas de
numéro de version.

---

## 03-09-2026 (publication) — La 1.26.0 est sortie, le gel levé

**Fait.** Publication de la **1.26.0** : multicomptes (1.24.0), archivage (1.25.x),
import OFX et la correction du pointage faite le matin même. Les cinq porteurs du
numéro remontés ensemble — `APP_VERSION` et l'historique de `constants.py` y étaient
déjà, restaient l'en-tête de `Lisez-moi.txt`, la ligne de version du README, le
`softwareVersion` du JSON-LD et le manifeste Scoop. Les deux encadrés ⏳ « en
développement » retirés du README, en français et en anglais.

Archive construite avec `outils/faire_archive.py` (jamais `Compress-Archive`) : 182
fichiers, aucune entrée de dossier. Release `v1.26.0` créée sur le tag du commit de
préparation.

**Pourquoi.** Le gel décidé la veille visait à ne pas déplacer la cible pendant la revue
Winget. Mais la PR #416272 est en revue manuelle **depuis le 22 août**, la relance du
29 août est restée sans réponse, et ces revues durent souvent des mois. Priver les
utilisateurs du multicomptes, de l'archivage et de l'import OFX pendant une durée
inconnue coûtait plus cher que le risque, qui est réparable : si un modérateur demande
la version courante, mettre la PR à jour est courant chez `winget-pkgs`, et le CLA, la
politique de confidentialité et l'échange sur Policy 1.8 sont acquis.

**Ce qui protège la PR, vérifié et non supposé.** Son manifeste déclare une adresse et
une empreinte figées, celles de l'archive `v1.23.0`. Publier une nouvelle release ne les
touche pas : contrôle fait après coup en téléchargeant l'archive `v1.23.0` depuis
l'adresse publique — son empreinte correspond **au bit près** à celle du manifeste
soumis. Les manifestes Winget du dépôt sont restés en 1.23.0, et le `git status` du
dossier `winget/` a été vérifié vide avant le commit.

**Contrôles après publication.** Archive `v1.26.0` retéléchargée depuis l'adresse
publique : son empreinte correspond à celle du manifeste Scoop. Les deux badges — celui
du README qui lit le dernier *tag*, celui de la page qui lit la dernière *release* —
affichent 1.26.0. La page de présentation, interrogée avec une chaîne de requête pour
contourner les deux caches, sert bien le nouveau JSON-LD. L'archive contient l'exécutable
reconstruit le matin, empreinte identique à celle installée sur le poste.

**Contrôle Scoop de bout en bout**, fait après coup : `scoop update` — le bucket ne se
rafraîchit pas tout seul — puis `scoop install pecule`, qui télécharge l'archive depuis
l'adresse publique et **vérifie lui-même son empreinte** (« Checking hash … ok »). Le
`pre_install` a bien créé `comptes.db` comme **fichier** vide et non comme dossier, le
piège qui faisait mourir l'application sur « unable to open database file ». Exe installé
en 1.26.0, empreinte identique à celle du poste. Puis
`scoop uninstall pecule --purge` **aussitôt** : cette copie est vide et son raccourci du
menu Démarrer masquerait l'installation réelle. Vérifié après coup qu'il ne reste ni
dossier, ni données persistées, ni raccourci, et que l'installation de `F:\budget-app` est
intacte.

**Reste.** Ne **jamais** supprimer la release `v1.23.0` ni son archive tant que la PR
Winget n'est pas soldée : l'empreinte du manifeste en dépend, et la casser condamnerait
la demande. À la clôture de la PR seulement, remonter les manifestes Winget.

---

## 03-09-2026 (nettoyage) — Purge des données réelles restées dans le dépôt public

**Fait.** Passe complète sur tous les fichiers versionnés, à la recherche de ce qui
identifie André ou son argent. Le journal a d'abord été nettoyé de ses montants (solde,
encours de carte, prix d'un abonnement) et d'un nom de commerce. Mais la recherche élargie
a trouvé bien pire, dans les **tests de l'import OFX** écrits le 1er septembre : le
fixture était un extrait **littéral** d'un relevé, avec le **numéro de compte** (répété
dans l'identifiant de carte, et un second compte dans le test multi-comptes), le montant
d'une pension et le nom de sa caisse, une **référence de mandat SEPA**, les **quatre
derniers chiffres de la carte**, un **numéro de prêt**, l'encours et le solde. Tout est
remplacé par des valeurs rondes ou nulles, manifestement inventées.

Trois autres endroits corrigés au passage : la docstring d'en-tête de `ofx_import.py`, qui
illustrait le format OFX avec la même référence SEPA réelle ; un montant réel dans
`test_csv_import.py` et dans `test_recurring.py` ; et surtout **`docs/import-csv-bpce.html`,
page publiée du site**, dont l'exemple de nom de fichier portait le vrai numéro de compte.

**Pourquoi.** Le dépôt est public : page GitHub Pages, releases, manifeste Scoop. Le même
nettoyage avait été fait en août 2026 ; les tests écrits depuis ont réintroduit des données
réelles, parce qu'ils partent de cas vécus et en gardent les chiffres. **Ce n'est donc pas
un incident isolé mais un risque récurrent** : tout fixture recopié d'un relevé est à
neutraliser avant le commit, pas après.

Deux pièges rencontrés dans le nettoyage lui-même :
1. **Changer une valeur Python sans changer la ligne CSV correspondante casse les tests** —
   c'est arrivé, un test est tombé aussitôt. Un montant vit souvent en trois écritures :
   valeur Python, chaîne du fichier de relevé, et format français `-125,00`.
2. Neutraliser un **libellé** oblige à revoir ce qui s'y accroche : le motif d'une règle de
   catégorisation visait « bouygues », devenu inutile une fois le libellé remplacé.

227 tests au vert après coup.

**Reste.** Les données neutralisées **restent dans l'historique git** et sur GitHub :
retirer une valeur d'un fichier ne l'efface pas des commits antérieurs. Les effacer
vraiment demanderait de réécrire l'historique et de forcer la publication — opération
destructrice, et GitHub conserve un temps les objets devenus orphelins. Décidé de s'en
tenir au nettoyage du contenu actuel, qui est ce que lisent les visiteurs.

---

## 03-09-2026 (fin) — Audit des récurrences contre douze mois de relevés

**Fait.** Chaque récurrence du compte courant confrontée aux opérations réellement passées
en banque sur douze mois (montant médian, jour, régularité), puis recherche inverse : les
opérations mensuelles qu'aucune récurrence ne déclare, via `detect_recurring_candidates`.
Trois corrections appliquées — deux montants revalorisés sans que la récurrence suive, et
un abonnement mensuel que rien ne déclarait. Le script d'audit est conservé dans
`outils/audit_recurrences.py`.

**Pourquoi.** Une récurrence fausse ne se voit pas : le prévisionnel reste plausible. Seule
la confrontation aux relevés la débusque. Le rapprochement de l'audit se fait sur
`_recurring_norm_label`, la même clé que l'application, pour raisonner comme elle.

Quatre pièges méthodologiques rencontrés, à retenir pour un prochain audit :

1. **La médiane sur douze mois ment quand un montant vient de changer** — elle garde
   l'ancien. Regarder les trois ou quatre derniers passages, pas la moyenne.
2. **Un libellé bancaire peut couvrir plusieurs contrats.** Un assureur en portait quatre
   sous le même libellé : l'audit criait « montant instable » alors que la récurrence, qui
   n'en vise qu'un, est juste. C'est la **sous-catégorie** qui sépare les contrats, pas le
   libellé.
3. **« N mois sur 12 » ne veut rien dire sans regarder si ces N mois sont consécutifs.**
   Une récurrence couvrant six mois sur douze semblait sporadique ; ces six-là étaient
   consécutifs et tous le même jour — un abonnement récent. La supprimer aurait creusé un
   trou mensuel dans le prévisionnel. Un compteur de couverture ne distingue pas les deux ;
   seules les dates le font.
4. **Les tranches futures créées volontairement** (voir l'entrée sur les prêts ci-dessous)
   n'ont par construction aucune contrepartie dans le passé : les écarter du rapport avant
   de conclure.

**Le compte secondaire n'avait aucune récurrence** — son prévisionnel était vide. Une seule
lui a été créée, la seule qu'il ait. Son libellé reprend exactement celui de son relevé, qui
diffère d'un caractère de celui du compte courant : les deux clés de rapprochement ne
coïncident pas, et reprendre le libellé d'un compte sur l'autre aurait cassé le pointage.
Vérifié que la nouvelle récurrence ne fait pas doublon avec les échéances déjà saisies
d'avance sur ce compte : elles ressortent « déjà couvertes ».

**Les saisies anticipées vérifiées ensuite.** Quatre opérations étaient à la fois `prevue=1`
et `pointee=1` — combinaison contradictoire, puisque le solde bancaire réel se calcule sur
les opérations **pointées** (`bilan.py`), drapeau `prevue` indifférent : deux d'entre elles
pesaient donc déjà sur le solde sans être confirmées.

**Cause trouvée dans le code, ce n'était pas une fausse manœuvre** : le prévisionnel crée
bien ses échéances avec `pointee: 0` (`previsionnel.py`), et `toggle_pointee`
(`operations.py`) **ne retirait pas le drapeau `prevue`** quand on pointe. Une prévision
confirmée à la main restait donc éternellement affichée comme prévision — et se retrouvait
exclue des candidates au rattachement à l'import (`csv_import.py`, qui exige `prevue and
not pointee`), ne laissant contre les doublons que les filets d'identité.

Trois de ces opérations étaient bien passées : drapeau `prevue` retiré. La quatrième est un
achat par carte **en cours** — fait, pas encore débité : laissée telle quelle, et c'est le
bon état, sa date de valeur au 4 du mois suivant faisant qu'elle n'entrera dans le solde
qu'au débit différé, exactement comme la banque le fera.

**Puis la correction dans l'application.** `toggle_pointee` (`database.py`) retire désormais
le drapeau `prevue` quand on pointe : pointer, c'est dire « la banque l'a passée », donc
l'échéance cesse d'être une prévision. Le retour en arrière ne le rend pas — en dépointant,
rien ne permettrait de deviner que l'opération avait été saisie d'avance.

Fait dans l'ordre : **deux tests écrits d'abord**, vus échouer
(`test_pointer_une_prevision_la_confirme`, `test_depointer_ne_recree_pas_une_prevision`),
puis la correction. Le `CASE WHEN pointee = 0` lit la valeur d'AVANT la bascule — c'est ce
qui distingue « on est en train de pointer » de « on dépointe ». 227 tests passent, et le
comportement a été vérifié sur une **copie** de la base réelle.

Entrée ajoutée au journal de version **sous la 1.26.0**, non publiée et donc encore ouverte,
plutôt que d'ouvrir une 1.26.1 avant même que la précédente soit sortie.

**Exe reconstruit et installé dans la foulée.** `Construire-Exe.bat` n'a pas été lancé
(interactif, et son étape 4 écrase l'installation réelle sans contrôle) : ses étapes 2 et 3
ont été rejouées à la main — `outils/version_exe.py`, puis PyInstaller `--onedir
--windowed` avec chemins **absolus** pour `--icon`, `--version-file` et `--add-data`,
résolus depuis le `--specpath` et non depuis le dossier courant. Mise à jour de
l'installation à l'identique de l'étape 4 : `Pecule.exe` copié et `_internal` synchronisé
par `robocopy /MIR`, rien d'autre — ni la base, ni `sauvegardes/`, qui vivent à la racine
de l'installation et non dans `_internal`. Ancien exécutable conservé.

Contrôles : empreinte SHA-256 identique entre `dist/` et l'installation, titre de la
fenêtre « Pécule — v1.26.0 », base de données inchangée au bit près, intégrité ok.

Note : chercher la chaîne SQL corrigée dans l'exe ne prouve rien — PyInstaller compresse les
`.pyc` dans son archive, les littéraux n'y sont pas en clair. La preuve tient à la chaîne
source → build : les 227 tests passent sur le source, et PyInstaller a lu ce source-là.

**Reste.** Rien d'ouvert.

---

## 03-09-2026 (suite) — Rachat de crédits : des échéances manquaient au prévisionnel

**Fait.** Le tableau d'amortissement d'un rachat de crédits à la consommation confronté à la
récurrence correspondante : elle s'arrêtait **neuf mois trop tôt**, autant d'échéances
absentes du prévisionnel. Corrigé, et la dernière échéance — celle qui solde le prêt, d'un
montant légèrement différent — modélisée à part comme pour les prêts immobiliers.
L'assurance externalisée de ce rachat n'avait **aucune date de fin** : bornée à la dernière
échéance du prêt, une assurance emprunteur ne survivant pas à son crédit.

**Pourquoi.** Le prélèvement a changé de jour en cours de route : fin de mois d'abord, puis
le 10, avec un mois qui n'a rien vu passer — l'échéance avait glissé au mois suivant. Le
tableau, antérieur de huit mois, raisonne encore en fin de mois. Tout le calendrier a donc
été décalé d'un cran. Contrôle : le prévisionnel génère désormais **exactement** le nombre
d'échéances restantes du tableau, et leur total tombe au centime.

**Reste.** Deux points à confirmer sur pièce, le tableau utilisé datant de huit mois : le
**glissement d'un mois** est déduit des relevés, pas d'un document — un tableau réédité
trancherait ; et la date de fin de l'assurance est une hypothèse (fin du prêt), qui tombera
plus tôt si ce contrat porte une limite d'âge.

---

## 03-09-2026 — Prévisionnel : deux prêts immobiliers remis d'aplomb

**Fait.** Lecture des certificats et des tableaux d'amortissement de deux prêts immobiliers
souscrits ensemble, puis mise à jour des récurrences. La mensualité du prêt principal était
juste ; les deux autres non. L'assurance du prêt à taux zéro courait jusqu'à la fin de
celui-ci alors qu'elle s'arrête bien plus tôt, et le **remboursement du PTZ lui-même**
n'était pas déclaré du tout.

**Pourquoi.** Un PTZ est un long différé suivi d'une phase d'amortissement : il ne coûte que
son assurance pendant des années, puis prend le relais du prêt principal qui vient de
s'éteindre. Le prévisionnel modélisait donc une assurance qui ne sera plus prélevée et
ignorait tout le capital à rembourser ensuite. Deux erreurs qui se compensaient à peu près
en montant mensuel, jamais dans le temps. L'assurance s'arrête le même mois sur les deux
prêts : c'est l'âge limite du contrat.

**Trois échéances sortent du rythme** (deux au mois de bascule de l'assurance, une au solde
final). Chaque récurrence a été **découpée en tranches** plutôt que complétée par une ligne
d'ajustement, pour qu'un mois ne porte jamais qu'une seule échéance attendue, du bon
montant : sinon le rapprochement du mois de bascule aurait soldé l'échéance ordinaire et
laissé traîner un complément. Les libellés restent identiques d'une tranche à l'autre, sans
quoi la clé de rapprochement change et la passe 1 (libellé **et** montant) ne joue plus.

Contrôle : aucun mois en double, aucun trou dans les trois familles, et le capital du PTZ
tombe désormais au centime exact.

**Reste.** Rien d'ouvert sur ces prêts.

---

## 02-09-2026 — Audit des notices : l'intégrée est juste, la copie déployée était en retard

**Fait.** Les trois documents d'aide ont été confrontés au code, pas à leur date.
La **notice intégrée** (`comptesbudget/ui/views/notice.py`, bouton 📖 Notice) est
**exacte** : ses 14 outils du menu de gauche sont exactement les 14 `add_btn` de
`main_window.py`, ses 7 onglets les 7 onglets réels, et les nouveautés des trois
dernières versions y figurent — « Plusieurs comptes » (1.24.0) en section 2,
« Archiver » (1.25.0) en section 7, l'import OFX (1.26.0) avec ses deux versions
de format. Le `Lisez-moi.txt` du dépôt était déjà juste depuis le matin. Seule la
copie déployée dans `F:\budget-app\Pecule\` était restée à l'en-tête
« version 1.26.0 » d'avant le gel : elle a été remplacée par la version du dépôt.
La sauvegarde prise au passage a été supprimée dans la foulée, une fois vérifié
que le fichier en place était identique à celui du dépôt : son contenu vit de
toute façon dans l'historique git.

**Pourquoi.** Un audit par mots-clés m'avait d'abord fait conclure à tort que le
multicomptes n'était pas documenté : je cherchais « multicompte », quand la
notice écrit « **Plusieurs comptes** » — le vocabulaire de l'utilisateur, pas
celui du code. Leçon : comparer des **listes** (boutons réels contre boutons
décrits), jamais la présence d'un mot choisi par moi.

**Reste.** Rien d'ouvert. À noter pour les publications futures : la notice
intégrée **ne porte aucun numéro de version**, ce qui la met à l'abri de
vieillir toute seule — c'est un bon choix, à conserver.

## 02-09-2026 — Audit README + manifeste : gel de publication à 1.23.2

**Fait.** Audit du README et du manifeste Scoop (`bucket/pecule.json`). Manifeste
vérifié intègre : son empreinte SHA-256 correspond au bit près à l'archive
`v1.23.2` en ligne, et l'URL d'installation `…/main/…` du README est valide
(branche par défaut = `main`). La ligne d'en-tête du README, qui affichait
« Version applicative : 1.26.0 », devient « Version publiée : **1.23.2**. La
**1.26.0** … est en cours de développement et n'est pas encore téléchargeable ».
Commité (`2b2b140`) et poussé sur `main` — le push a aussi emporté le commit
local « Journal » `96038bc` qui n'était pas encore en ligne. Puis, dans la
foulée, `Lisez-moi.txt` (en-tête ramené à 1.23.2 + note « 1.26.0 en
developpement ») et deux encadrés ⏳ (FR / EN) en tête des fonctionnalités du
README — commit `9162664`.

**Pourquoi.** Le code est monté à 1.26.0 (multicomptes 1.24, archivage 1.25, OFX
1.26) sans être publié : le README promettait donc une version que personne ne
peut télécharger. Décision : **geler la publication à la 1.23.2 tant que la PR
winget-pkgs #416272 n'est pas soldée**, pour ne pas déplacer la cible pendant la
revue Microsoft — même logique que les manifestes Winget laissés en 1.23.0.

**Reste.** À la publication de la 1.26.0 (PR acceptée) : retirer les deux
encadrés ⏳ du README et remonter d'un bloc README + `Lisez-moi.txt` + manifeste
Scoop + JSON-LD + `APP_VERSION`, puis tagguer la release.

## 01-09-2026 — Import des relevés au format OFX (1.26.0)

**Fait.** Nouveau module `comptesbudget/ofx_import.py` et son jeu de 33 tests.
Pécule lit désormais les relevés OFX (et leur variante `.qfx`), en plus du CSV
et du QIF : même bouton, même glisser-déposer, notice et README à jour.
Au passage, un remboursement de marchand du 06-08-2026 est repassé de « Carte
bancaire » à « Virement reçu », rejoignant les quatorze autres remboursements
d'achat. Et le compte rendu d'import ne montre plus de rectangle noir à la
ligne du débit différé : le pictogramme de carte bancaire ne fait pas partie
de Segoe UI, la police des boîtes de dialogue — mesuré avec
`QFontMetrics.inFont()` sur la police réellement rendue, celle du mode hors
écran ne valant rien pour ça (elle remplace tout par « Sans Serif » et
prétend qu'aucun symbole n'existe). Les trois autres symboles du message,
eux, sont bien dans la police et restent.

**Pourquoi.** La banque d'André propose le relevé en quatre formats — CSV,
PDF, QIF, OFX — et il a téléchargé celui d'août en OFX. Le CSV reste
disponible, mais autant lire les trois formats de données sur quatre.

Trois décisions méritent d'être retenues :

- **L'OFX est traduit en lignes de relevé, puis confié à l'import CSV**, comme
  le fait déjà le QIF. Une seule mécanique d'import à maintenir : dédoublonnage,
  règles, pointage automatique et rattachement des échéances prévues sont
  hérités tels quels.
- **Le type d'opération est déduit du libellé**, l'OFX ne le transportant pas :
  le relevé de compte de la BPCE n'écrit que DEBIT ou CREDIT, alors que le
  mémo annonce « PRLV », « VIR SEPA », « ECH PRET ». Les motifs sont cherchés
  comme des **mots entiers** — sans cela, « ASSURANCE RETRAITE » faisait
  partir une pension de retraite en retrait d'espèces. Et sur un relevé de
  compte, une somme **reçue** n'est jamais un paiement par carte : c'est ce
  qui range un remboursement de marchand au crédit en remboursement, comme
  André le fait.
- **La date de débit d'un achat carte vient de la FIN DU RELEVÉ**, pas de la
  date de l'achat. Un achat du 31-07 que la banque ne comptabilise qu'en août
  est prélevé le 4 septembre avec les autres, et non le 4 août.

**Vérifié.** Sur une **copie** de la base : les deux vrais relevés d'août
n'ajoutent rien (57 doublons reconnus, 1 récapitulatif de débit différé
écarté, solde inchangé). Puis, août effacé de la copie et reconstruit à partir
des seuls relevés : 57 opérations restituées, solde **identique au centime**,
les 25 achats carte tous datés du 04-09. Les deux seules
différences de type avec la saisie d'André étaient des corrections. L'import a
enfin été rejoué **par la fenêtre principale** elle-même, hors écran, pour
contrôler le branchement du bouton et du glisser-déposer. 225 tests au vert.

**Reste.** Rien n'est publié : GitHub, Scoop et le site restent en 1.23.2, et
c'est voulu. L'exécutable de `F:\budget-app\Pecule` a été reconstruit en
1.26.0 pour qu'André s'en serve tout de suite (l'ancien est conservé sous
`Pecule.exe.avant-1.26.0`) — il devance donc la version publiée, comme
déjà en août. Le commentaire de `qif_import.py` qui affirme que Pécule « suit
un seul compte par base de données » date d'avant le multicomptes : à corriger
un jour.

---

## 01-09-2026 — L'abonnement Claude AI en récurrence mensuelle

**Fait.** Ajout de l'opération récurrente « Anthropique (Claude AI) » sur le
Compte courant, le 1er de chaque mois, catégorie Abonnements,
type Carte bancaire, à partir du 1er septembre 2026. Insertion faite avec
`Database.insert_recurring()` plutôt qu'en SQL direct, base sauvegardée avant.

**Pourquoi.** Le libellé est le point délicat. La banque écrit
« Anthropique », pas « Claude AI » : or le prévisionnel rapproche une échéance
de l'opération réelle en comparant les libellés normalisés, mot à mot, le plus
court devant être le DÉBUT du plus long. Une récurrence nommée « Claude AI »
donne la clé `claude`, qui ne correspond jamais à `anthropique` — l'échéance
serait restée éternellement non soldée, en double avec l'opération réelle à
chaque import. En commençant par le mot de la banque, la clé devient
`anthropique claude`, dont `anthropique` est bien le préfixe : le
rapprochement fonctionne. Vérifié en simulant l'arrivée du relevé sur une
copie de la base.

**Puis.** André a signalé que l'échéance de septembre n'était pas encore
en banque et devait donc apparaître non pointée. Il avait raison, et le
motif est plus intéressant qu'il n'y paraît : ses 23 opérations prévues de
septembre étaient déjà générées (`prevue=1`, `pointee=0`) ; seule Claude AI
manquait, la récurrence ayant été créée après cette génération. La ligne a
été ajoutée à la main, avec les champs exacts de `_creer_operations` —
date de valeur au 04-10 via `date_debit_differe`, `pointee=0`, `prevue=1`.

**Le vrai défaut, structurel.** L'assistant ne reproposera jamais cette
échéance : `echeances_du_mois` retient une opération si sa date **ou** sa
date de valeur tombe dans la fenêtre du mois. Pour une carte à débit
différé, l'opération du mois M porte une date de valeur au 4 du mois M+1 —
elle solde donc systématiquement l'échéance de M+1. Mesuré : septembre et
octobre sont `_deja=True`, novembre ne le devient qu'une fois l'opération
d'octobre créée. Le défaut ne s'était jamais manifesté parce que Claude AI
est la **seule récurrence de type « Carte bancaire »** sur 24 — les autres
sont des prélèvements et virements, sans différé.

**Corrigé.** André a choisi de réparer le moteur plutôt que de compenser à la
main. Deux tests écrits d'abord, dont un qui échouait bien sur le symptôme
exact (`_deja` vrai pour octobre) ; le second garde le cas ordinaire, où la
date de valeur doit continuer de servir — un prélèvement présenté le 31-07 et
daté du 03-08 solde l'échéance d'août.

La correction tient en une règle : dans `echeances_du_mois`, une opération
payée par **carte** n'est plus rapprochée que sur sa **date d'opération**. Sa
date de valeur est celle du prélèvement groupé du mois suivant, pas le
décalage de quelques jours d'un prélèvement de fin de mois : elle ne dit rien
du mois auquel l'achat se rattache. Le critère « type contenant *carte* »
était déjà écrit deux fois (Bilan, Prévisionnel) ; il devient
`utils.est_paiement_carte()`, à côté de `date_debit_differe` dont il partage
le sujet. Les deux appels existants n'ont pas été refaits — ajouter sans
remanier.

Résultat sur les données réelles : septembre reste soldé, octobre à décembre
repassent à « à proposer », et les 24 échéances de septembre restent toutes
reconnues. 192 tests au vert, aucun écart `ruff` nouveau (les deux points-
virgules signalés préexistaient).

**Exécutable reconstruit.** `APP_VERSION` reste à **1.25.3** : comme le
10-08-2026, l'exe installé devance la version publiée pour qu'André profite
tout de suite du correctif. Le numéro sera incrémenté à la prochaine
publication — vérifier alors ce qui est dans le source sans être sorti.
Construit en rejouant les étapes 2 et 3 de `Construire-Exe.bat` (jamais le
`.bat` lui-même, dont la dernière étape écrase l'installation sans contrôle),
puis `Pecule.exe` et `_internal` seuls recopiés vers `F:\budget-app\Pecule` —
`comptes.db` vérifiée par empreinte avant/après, inchangée, et les
10 sauvegardes intactes. L'ancien exe est conservé sous
`Pecule.exe.avant-correction`.

**Contrôler un exe, pas à l'œil.** Chercher `est_paiement_carte` dans le
binaire ne donne rien : le code est compressé dans l'archive PYZ, et un
premier test a donc conclu à tort à son absence. La preuve se fait en lisant
l'archive — `CArchiveReader` puis `ZlibArchiveReader`, et inspection des
`co_names` du module embarqué. Les deux modules la portent bien.

**Classeur, puis alignement des deux outils.** Deux écritures dans
« Budget 2026.xlsx » par Excel COM : l'abonnement porté à l'encours CB de
septembre, et un achat non pointé reporté de l'encours d'août vers celui de
septembre — la banque ne l'ayant pas rattaché au lot du 4-09, il partira au
suivant. Le prélèvement du 4 septembre diminue d'autant. Contrôle après coup
en comparant le XML du fichier à celui de sa
sauvegarde : graphiques, graphiques miniatures, tableaux et validations
intacts ; une seule mise en forme conditionnelle a bougé, étendue d'une ligne
pour suivre le tableau.

Restait un désaccord entre les deux outils : Pécule datait ce débit
au 04-09, le classeur au 04-10. Sa date de valeur a été
décalée d'un lot (`date_debit_differe` appliqué à la date de valeur, pas à la
date d'achat). Les deux disent maintenant la même chose — lot du 4 septembre
sur 26 opérations, une seule reportée au 4 octobre. Le prévisionnel
n'a pas bougé : depuis la correction du matin, les cartes se rapprochent sur
la date d'achat, que la date de valeur ne concerne plus.

**Le piège de la séance.** PowerShell fige le type du premier paramètre passé
à `Value2` sur un objet COM : après un nombre, écrire une chaîne lève
`InvalidCastException` — et dans l'autre ordre, le message s'inverse. Il n'y a
pas de « bon ordre » ; il faut écrire en liaison explicite via `InvokeMember`.
Le premier essai a échoué à mi-parcours et le classeur a été restauré depuis
sa sauvegarde ; la méthode a ensuite été mise au point sur une copie avant de
toucher à l'original. Noté en mémoire avec les quatre autres pièges Excel.

**Reste.**

- Le correctif est **commité et poussé** sur `main`. Rien n'est **publié**
  pour autant : ni release, ni tag, et `APP_VERSION` reste à 1.25.3 — la page
  de présentation ne bougera qu'à la prochaine version.
- ~~Aucune règle de catégorisation pour « Anthropique »~~ — **ajoutée** :
  motif `ANTHROPIQUE`, sens `debit`, vers Abonnements / Abonnements, sans
  montant figé (le tarif d'un abonnement bouge). Simulée sur toute la base
  avant insertion : elle reconnaît les trois opérations existantes, n'en
  reclasse aucune et n'entre en conflit avec aucune des 73 autres règles.
  Vérifiée ensuite par le vrai moteur `apply_rules_to_tx` sur cinq libellés,
  dont un suffixe bancaire et un tarif différent, tous classés — et un
  remboursement (crédit), qui reste bien non classé. Cette règle vit dans la
  base d'André, pas dans le dépôt : elle n'est pas concernée par le commit.
- ~~Les appels dupliqués du critère « carte »~~ — **faits**. Ils étaient
  trois, non deux : `is_cb` et `est_carte`, deux noms pour la même chose dans
  le même fichier (`bilan.py`), plus une expression en clair dans
  `previsionnel.py`. Les trois définitions locales tombent, tout passe par
  `est_paiement_carte()` : le critère n'est plus écrit qu'à un seul endroit du
  projet, et sous un seul nom. Deux lignes devenues trop longues ont été
  repliées — l'une atteignait 110 caractères, la plus longue du fichier.

  Contrôle du remaniement : `BilanView` construit hors écran sur une copie des
  vraies données, indicateurs et bandeaux relevés, puis le même relevé sur le
  code d'avant (`git stash`). **Aucune différence** — mêmes six indicateurs,
  mêmes bandeaux. 192 tests, `ruff --select F` propre. L'exécutable n'a pas
  été reconstruit : à comportement identique, il n'y avait rien à y porter.

---

## 31-08-2026 — Le README confronté au code : sept écarts

Séance d'audit : plutôt que relire le README, le confronter au code, et
lancer les commandes qu'il annonce au lieu de les croire sur parole. Trois
projets y sont passés le même jour ; celui-ci était le seul à porter un vrai
défaut de fonctionnement.

### Le seul écart qui n'était pas documentaire

`labels.py` annotait `dict | None`, notation apparue en **Python 3.10**, alors
que le README promet 3.9 à deux endroits. Sur un 3.9, l'import du module lève
une `TypeError` et l'application ne démarre pas. Une seule ligne dans tout le
projet, corrigée en `Optional[dict]`, la forme employée partout ailleurs.

`tests/test_compat_python.py` verrouille ce cas. Il relit le code source avec
`ast` au lieu de l'exécuter : il voit donc le problème même en tournant sur
3.13, où il ne se manifeste pas. Il a bien échoué avant la correction, sur la
ligne exacte.

### `sync.py` n'était pas dormant

Le README le présentait trois fois comme *dormant*, « plus câblé à l'interface
depuis la v1.9.5 ». Il porte en réalité les boutons **💾 Exporter (JSON)** et
**♻️ Restaurer (JSON)** du menu de gauche. Deux fonctions visibles par
l'utilisateur, absentes du README en français comme en anglais : une section
les décrit désormais.

### Les cinq autres

- La **Notice** n'est plus un onglet depuis qu'elle s'ouvre en fenêtre — le
  commentaire du code le disait déjà. Le tableau annonçait huit onglets, le
  code en crée sept.
- Sur **`ruff`**, l'affirmation et la commande étaient fausses toutes les deux.
  `ruff check comptesbudget` rend 99 erreurs, car sans `--select F` les règles
  de style s'ajoutent. Restreint au jeu F annoncé, il restait deux imports
  inutilisés : `QFrame`, vraiment mort, retiré ; `_app_dir`, réexport
  volontaire, marqué `noqa`.
- **`comptes_sync.json`** figurait parmi les fichiers de données. `SYNC_PATH`
  n'est qu'une valeur par défaut jamais utilisée : le fichier n'est jamais créé.
- **`docs/`** — les sept pages du site publiées par GitHub Pages — ne figurait
  pas dans l'arborescence, non plus que `tests/`, `bucket/` et `winget/`.
- Le **diagramme** oubliait que `main_window` dépend directement de la
  fondation et du métier. L'architecture n'est pas en cause, les flèches
  manquaient.

### Ce qui reste

- **Les 99 erreurs `ruff` hors jeu F** n'ont pas été traitées : 87 E702 (deux
  instructions sur une même ligne), 7 E741 (noms de variables ambigus), et
  quelques autres. Choix assumé — le README dit maintenant pourquoi la
  commande porte `--select F`. Deux façons de fermer le sujet un jour : les
  corriger, ou poser un `ruff.toml` comme dans les deux autres projets, pour
  qu'un `ruff check` sans argument dise vrai tout seul.
- **La 1.25.3 n'est pas publiée.** La dernière release téléchargeable, le
  manifeste Scoop et `docs/index.html` restent en 1.23.2 ; le code du dépôt est
  en avance de six versions.
- **Le paquet Winget** est toujours en attente de revue.

---
