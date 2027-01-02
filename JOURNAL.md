> Entrées d'avant le 01-10-2026 : `JOURNAL-archive-jusqu-au-30-09-2026.md`, dans le même dossier (déplacées le 05-11-2026, sans être réécrites ; seul le prénom de l'auteur y a été remplacé par « l'auteur » le 20-11-2026).

## 02-01-2027 (2) — Retour d'un utilisateur sur la 1.43.16 : périodes et couleurs

**Fait.** Retour reçu par mail et réponse envoyée. Le menu de gauche rend la navigation plus claire. « 30 derniers jours » et « Trimestre précédent » (bouton « Du … au … » des Opérations) font doublon avec la période de la barre du haut : il demande de les rassembler. Il préférait les anciennes couleurs du thème clair. Aucun code touché.
**Pourquoi.** La remarque sur les périodes est juste : la barre du haut commande tous les écrans, « Du … au … » seulement les Opérations. Pour les couleurs, un seul avis, sans précision : rien n'est changé.
**Reste.** Étudier le regroupement des deux choix de période, pour une version suivante, sans date promise ; décider d'abord ce que montre le Budget, prévu par mois, sur « 30 derniers jours ». Attendre ses précisions sur les couleurs.

## 02-01-2027 — Site et README : mention de la signature retirée

**Fait.** Page `docs/signature.html` retirée, ainsi que ses liens (accueil, six pages, plan du site) ; README en français et en anglais : « Pécule n'est pas signé ».
**Pourquoi.** SignPath Foundation n'a pas retenu la demande : projet pas encore assez connu du public. Une nouvelle demande reste possible plus tard ; la page est dans l'historique.
**Reste.** Aucune version n'est signée. La 1.42.29 reste la version proposée, aucun fichier à télécharger n'a changé. La fabrication par GitHub est gardée, lancée à la main seulement.

## 01-01-2027 — Code public : préparation de la signature

**Fait.** À partir du code public (1.43.16) : page `docs/signature.html`, textes du README et du site, liens « Signature » ; recette `.github/workflows/fabrication.yml`, lancée à la main seulement, sans droit d'écriture ; nouvelle icône dessinée par `outils/dessiner_icone.py`. Le programme lui-même n'est pas modifié.
**Pourquoi.** SignPath Foundation demande une page publique sur la signature, une fabrication vérifiable et des composants sous licence libre. L'icône précédente venait d'une banque d'icônes à la licence inconnue.
**Vérifié.** 1793 tests sur 1793, sur le PC et sur les machines de GitHub (essai dans un dépôt privé). Programme, installeur et archive fabriqués, programme ouvert une fois ; installeur non essayé.
**Puis.** Demande envoyée à SignPath Foundation le même jour ; README et site mis à jour.
**Reste.** La réponse de SignPath ; aucune version n'est signée. La 1.42.29 reste la version proposée. À la réunion avec la version suivante, ajouter à la recette les licences et le module de chiffrement (un test le rappelle). Captures et vidéo du site : elles montrent encore l'ancienne icône.

## 31-12-2026 (5) — Version suivante : reconnaître le compte à l'import

**Fait.** Sur la branche `prochaine-version`, tests d'abord. Pécule lit le numéro du compte dans le relevé (OFX, QIF, CSV sans titres), sinon dans le nom du fichier, et le retient (`reconnaissance_compte.py`). Relevé d'un autre compte : il prévient avant d'importer ; numéro jamais vu : il demande une fois à quel compte il appartient, et peut créer ce compte (`ui/compte_du_releve.py`) ; pas de numéro : il prévient si au moins trois opérations sont déjà dans un autre compte. « Ne pas importer » est le bouton par défaut. Le compte rendu nomme le compte rempli, chaque fichier d'un lot va dans le sien. « Mes comptes » montre les numéros et sait les oublier. Notice et README complétés.
**Vérifié.** Suite complète : 1952 tests sur 1952, dont 71 nouveaux. Vraie fenêtre sur la copie d'une base réelle : 33 relevés CSV d'une même banque, tous reconnus ; 32 dirigés vers leur compte, le dernier arrêté par le garde-fou des doublons ; aucune opération ajoutée. Fenêtres regardées en image, en clair et en sombre.
**Puis.** Tailles de texte Grande et Très grande essayées sur les trois fenêtres, en clair et en sombre : aucun texte coupé. Défaut trouvé et corrigé, tests d'abord : avec dix comptes en Très grande (seize en Normale), les boutons passaient sous le bas d'un écran 1366 × 768 ; la liste défile au-delà de six comptes. Un nom de fichier très long est raccourci au milieu. Suite : 1955 sur 1955.
**Exe d'essai.** Construit à part, titre « ESSAI », réglages séparés de ceux du Pécule installé, sur une copie d'une base réelle. Import joué dans le vrai programme : numéro jamais vu, question posée, compte choisi rempli et affiché ; même relevé ensuite, avertissement « autre compte », refus sans rien changer. Fermeture normale.
**Pourquoi.** Incident du 16-09-2026 : 75 opérations dans le mauvais compte. Les numéros sont rangés dans les réglages et non dans la table des comptes, que l'export JSON recopie en entier : la structure de la base ne change pas et un numéro ne part pas dans l'export. Comparer les seules opérations ne suffisait pas : 8 relevés sur 33.
**Reste.** Aucun vrai relevé OFX ou QIF essayé, ni aucune autre banque : seulement des fichiers fabriqués. Un relevé sans numéro ni opération connue entre encore dans le compte ouvert. L'installeur n'a pas été essayé. Rien installé, rien poussé.

## 31-12-2026 (4) — Version suivante : « Reprendre un fichier » emporte les factures jointes

**Fait.** Sur la branche `prochaine-version`. La reprise recopie aussi les factures citées par la base, y compris depuis une copie du dossier `sauvegardes`. Chaque copie est comparée à son original ; une facture déjà en place n'est pas écrasée, l'ancienne installation n'est pas touchée. S'il en manque, les comptes sont repris quand même et le message dit combien, et où copier `pieces`. Notice (dont « Changer d'ordinateur »), Lisez-moi et message de bienvenue complétés. Tests d'abord : 8 vus en échec ; suite 1881 sur 1881, dont 9 nouveaux. Les deux messages regardés en image, en clair.
**Pourquoi.** Seule la base était recopiée : après un changement d'ordinateur, les opérations citaient des factures introuvables.
**Reste.** Pas essayé dans un exe. Rien installé, rien poussé.

## 31-12-2026 (3) — Version suivante : mot de passe facultatif

**Fait.** Sur la branche `prochaine-version`. « Mes données… » › « Mot de passe » chiffre la base et ses sauvegardes automatiques (SQLCipher, module `sqlcipher3`), change le mot de passe ou le retire. Avertissement à cocher, puis clé de secours à imprimer ou à enregistrer, dont on recopie un groupe avant que rien ne soit modifié. Au lancement, le mot de passe est demandé ; la clé de secours ouvre aussi et fait choisir un nouveau mot de passe. Toutes les ouvertures de la base passent par `coffre.py` ; `protection.py` convertit à côté, relit tout, compare, puis remplace d'un coup ; l'ancien fichier lisible part à la Corbeille. Notice, README, Lisez-moi, page de confidentialité, licence de SQLCipher et scripts de construction suivent.
**Vérifié.** Suite complète : 1872 tests sur 1872, dont 49 nouveaux. Suite rejouée avec 1 065 bases de test chiffrées : aucun défaut de Pécule, les seuls échecs venaient de tests qui relisent le fichier sans mot de passe ou qui partent exprès d'une base en clair. Exe d'essai construit à part, base inventée : mauvais mot de passe refusé, bon accepté, solde juste, base et sauvegarde du jour illisibles. Fenêtres regardées en image, en clair et en sombre.
**Pourquoi.** Décision de l'auteur du 01-12-2026 : facultatif pour toujours. Sans mot de passe, aucune question ni rappel, même module et même fichier qu'avant (gardé par des tests). La clé de secours a 14 groupes de 4 signes, et non 6 comme prévu : c'est la clé du fichier elle-même, si bien que toute copie s'ouvre seule, sans second fichier à ne pas perdre. En contrepartie, elle change avec le mot de passe.
**Reste.** Non protégés, et dit à l'écran : les factures jointes (`pieces`), les relevés, les exports, les sauvegardes externes déjà faites. Non essayé : Linux, une vraie imprimante, l'installeur. Un module de chiffrement dans l'exe peut changer l'avis des antivirus : refaire l'analyse avant la sortie. `erreurs.py`, commun aux trois applications, reconnaît aussi `sqlcipher3` : à reporter dans les deux autres. Rien installé, rien poussé.

## 31-12-2026 (2) — Sortie 1.43.16 refaite avec la correction des PDF

**Fait.** La correction des documents PDF (icône du titre énorme, coche « pointée » disparue), faite le jour même sur `prochaine-version`, est reprise seule dans `main` ; rien d'autre de cette branche n'entre dans la sortie. Lisez-moi, historique et notes de version complétés ; la notice promettait encore une coche sur la liste imprimée, corrigée et gardée par un test. Programme, archive et installeur reconstruits, empreinte reportée dans Scoop et Winget. Contrôle de publication : 1780 tests sur 1780, 10 pages et 42 fenêtres ouvertes ; seul point bloquant, les quatre anciens messages de commit déjà publics.
**Essayé.** 1.42.29 posée puis mise à jour par le nouvel installeur (60 opérations intactes), désinstallation, archive comparée fichier par fichier, installation Scoop depuis le PC. Installée chez l'auteur : titre vérifié, données identiques.
**Pourquoi.** Décision de l'auteur : le défaut existe aussi dans la 1.42.29 publique, autant le corriger tout de suite. Le numéro 1.43.16 est gardé par exception : il n'a jamais été publié et les annonces déjà prêtes le citent.
**VirusTotal.** Nouvel installeur : 1 moteur sur 67, Microsoft (`Trojan:Win32/Wacatac.B!ml`, détection automatique déjà vue le 02-10-2026) ; Defender local, à jour : rien. Signalé à Microsoft le jour même comme détecté à tort.
**Reste.** Relancer l'analyse le 01-01-2027 ; si l'alerte est toujours là, l'auteur décide de repousser ou non la sortie. Rien poussé.

## 31-12-2026 — Version suivante : Bilan plus clair et plus court, saisie guidée

**Fait.** Sur la branche `prochaine-version`, tests d'abord. **Indicateurs** : le Bilan sépare « Aujourd'hui » de la période choisie et dit quelle date il emploie ; « Solde en banque » porte le même nom partout ; l'écran Opérations montre « Pas encore en banque » entre ce solde et le « Solde final » ; le taux d'épargne montre son calcul et la part des virements internes. **Bilan** : textes raccourcis, détail de la période avant les douze mois, les deux graphiques côte à côte. **Saisie** : l'indispensable d'abord, le reste derrière « Plus d'options », montant et libellé cerclés tant qu'ils sont vides. Notice et impression suivent.
**Vérifié.** Suite complète de la branche : 1819 tests sur 1819. Ancien et nouveau Bilan comparés sur la copie d'une base réelle : 102 vues, mêmes chiffres, sauf le taux d'épargne qui affiche « — » quand la période n'a aucun revenu. Écrans regardés en image, en clair et en sombre.
**Puis.** Documents imprimés, défauts présents dans la 1.43.16 et corrigés sur la même branche : l'icône du titre sortait énorme dans le PDF du Bilan et du rapport du mois ; la coche des opérations pointées disparaissait du PDF des opérations, elle est remplacée par « pointée » en toutes lettres. Tests d'abord, suite complète : 1823 sur 1823 ; les trois PDF regardés.
**Pourquoi.** Un utilisateur a confondu « Solde en banque » et « Solde final » (30-12-2026). Les virements internes restent comptés dans le taux d'épargne (décision du 23-09-2026) : l'écran le dit, le calcul ne change pas.
**Reste.** Fusionner après la publication du 01-01-2027, jamais avant ; Lisez-moi, numéro et exe. Non essayé : une vraie imprimante. Trois plantages d'un script d'essai coupé net, cause non trouvée ; aucun en 30 fermetures normales. Rien poussé.

## 30-12-2026 — Un utilisateur trouve son solde faux après une saisie

**Fait.** Question étudiée dans le code publié (1.42.29) : aucune erreur de calcul trouvée. Sur une base inventée, l'écart décrit apparaît quand on compare « Solde en banque » (opérations pointées) et « Solde final » (toutes les opérations) alors que des dépenses ne sont pas pointées. Explication et marche à suivre envoyées par mail. Aucun code touché.
**Pourquoi.** C'est l'explication la plus probable, pas une certitude : son écran n'a pas été vu, et la saisie n'a pas été rejouée dans la vraie fenêtre.
**Reste.** Attendre sa réponse. Si c'est bien cela, voir comment rendre la différence entre les deux soldes plus claire, dans une version suivante.

## 29-12-2026 — Mise à jour depuis septembre essayée, deux points pour la version suivante

**Fait.** Version publique 1.37.0 posée à part avec une base inventée, fabriquée par le code du 16-09, puis mise à jour par l'installeur 1.43.16 : 46 opérations, 2 comptes, budgets, règles, réglages et archives sans aucun écart, soldes identiques, aucun doublon en réimportant le même relevé.
**Puis.** Sur la branche `prochaine-version`, tests d'abord : les titres répétés du relevé CSV du Crédit Agricole ne sont plus annoncés comme une « ligne illisible » (aucune opération ne manquait) ; colonne « Opérations » dans « Soldes des comptes », demandée par un utilisateur, avec le même nombre que « Mes comptes ». Suite complète de la branche : 1780 tests sur 1780. Fenêtre regardée en image, en clair et en sombre.
**Pourquoi.** Un utilisateur a peut-être encore une version de septembre. Le code de la sortie est gelé : rien de cela n'entre dans la 1.43.16.
**Reste.** Fusionner `prochaine-version` après la publication, jamais avant ; Lisez-moi (nouveautés) et nouvel exe ; prévenir l'utilisateur qui a demandé la colonne. L'installeur envoyé le 16-09 n'a pas été gardé : non essayé lui-même. Rien poussé.

## 29-12-2026 — Sortie du 01-01-2027 préparée en 1.43.16

**Fait.** Numéro 1.43.16 dans le README, le site, Scoop et Winget (manifestes validés par `winget validate`) ; page de confidentialité datée de la relecture du jour ; notes de version renommées et complétées (menus sous la barre des tâches, case Montant). Archive et installeur fabriqués à partir de l'exe déjà installé, sans le reconstruire. L'outil d'archive refusait les icônes de la nouvelle allure et leur licence : corrigé, test d'abord. Essais sur une base inventée : 1.42.29 posée puis mise à jour par le nouvel installeur (60 opérations intactes), désinstallation, archive lancée, Scoop réel avec une facture jointe retrouvée après une nouvelle pose. Contrôle de publication : 1775 tests sur 1775 ; seul point signalé, quatre anciens messages de commit déjà publics.
**Pourquoi.** Le jour de la sortie, il ne reste que les gestes de publication.
**Reste.** Publier le 01-01-2027. Pas essayé : un Windows neuf, l'avertissement au premier lancement, le téléchargement depuis GitHub. Rien poussé.

## 29-12-2026 — README, site et Scoop : les factures jointes prises en compte

**Fait.** Relecture du README et du site face au code, puis cinq corrections : Scoop conserve aussi le dossier `pieces` (test d'abord, vu en échec), page de confidentialité (données traitées, emplacement, comment tout effacer, en français et en anglais), page d'accueil et README (usage portable). Suite complète : 1773 tests sur 1773. Mise à jour Scoop rejouée avec des liens de même nature, sans Scoop : la facture suit. Pages modifiées regardées en local.
**Puis.** Petits défauts du site corrigés : page d'import (exceptions LCL et Qonto, montants « 1,250 », phrases du compte rendu), page des problèmes, carte « Période au choix » et logo sur l'accueil, captures refaites en 1.43.16 (données inventées). Suite complète : 1773 tests sur 1773.
**Pourquoi.** Les factures jointes vivent dans `pieces`, à côté de la base ; une mise à jour par Scoop les aurait laissées dans l'ancien dossier.
**Reste.** Même conseil à corriger dans la notice et le Lisez-moi, et « Reprendre un fichier » qui ne recopie que la base : au prochain exe. Le jour de la sortie : numéro de version et date de relecture de la page de confidentialité. Rien poussé.

## 28-12-2026 — Demande d'un utilisateur : nombre d'opérations par compte

**Fait.** Demande notée (une colonne dans « Soldes des comptes ») et réponse envoyée par l'auteur. Aucun code touché.
**Pourquoi.** Le contenu de la sortie du 01-01-2027 est arrêté.
**Reste.** La colonne, pour la version suivante.

## 28-12-2026 — 1.43.16 : les listes déroulantes non plus

**Fait.** Le filtre de `ui/menus.py` vaut aussi pour la fenêtre des listes déroulantes (même version que dans les deux autres applications). Tests d'abord (4 cas de plus, vus en échec avant). Suggestions à la frappe et calendrier des dates essayés près du bas : ils restaient déjà au-dessus. Suite complète : 1772 tests sur 1772.
**Pourquoi.** La 1.43.15 ne retenait que les menus.
**Puis.** 1.43.16 construite et installée chez l'auteur, base inchangée. Vu dans le programme, sur une copie placée en bas de l'écran : la liste des mois s'ouvre entière au-dessus de la barre des tâches. Contrôle avant livraison sans point bloquant. Rien poussé.

## 28-12-2026 — 1.43.15 : les menus ne passent plus sous la barre des tâches

**Fait.** Gel du code levé par l'auteur. Qt plaçait les menus d'après l'écran entier. Un filtre unique posé sur l'application (`ui/menus.py`) les ramène dans la zone utile : clic droit, bandeau, champs de saisie. Tests d'abord (5, dans `tests/test_menus_sur_l_ecran.py`, 3 vus en échec avant), défaut reproduit puis disparu avec Qt seul sur le vrai écran. Suite complète : 1768 tests sur 1768.
**Pourquoi.** « Supprimer cette opération » était cachée quand on ouvrait le menu près du bas.
**Puis.** 1.43.15 construite et installée chez l'auteur, base inchangée. Vu dans le programme, sur une copie, fenêtre agrandie : le menu du bas s'affiche en entier. Contrôle avant livraison sans point bloquant. Rien poussé.
**Reste.** Le filtre ne retient que les menus : une liste déroulante ouverte près du bas, fenêtre agrandie, passe encore sous la barre des tâches (reproduit avec le thème de l'application). Non corrigé.

## 28-12-2026 — 1.43.14 : les parts restent en vue quand on déplie en bas de liste

**Fait.** Gel du code levé par l'auteur pour ce défaut, vu à l'essai ci-dessous. Tests d'abord (5, dans `tests/test_depli_en_bas_de_liste.py`, 3 vus en échec sur l'ancien code). La liste défile juste ce qu'il faut après un dépliage, dans Opérations et dans la Recherche ; rien ne bouge si les parts sont déjà visibles ni quand on replie. Suite complète : 1762 tests sur 1762.
**Pourquoi.** Sinon le défaut partait avec la sortie du 01-01-2027, où la ventilation est une nouveauté.
**Puis.** 1.43.14 construite et installée chez l'auteur, base inchangée. Vue dans le programme, sur une copie : les parts d'une opération tout en bas de la liste s'affichent. Contrôle avant livraison sans point bloquant. Rien poussé.
**Reste.** Fenêtre agrandie, un clic droit sur une ligne du bas : la dernière entrée du menu passe sous la barre des tâches (vu deux fois en capture), non corrigé.

## 28-12-2026 — Ventilation essayée à la main sur la vraie base

**Fait.** 1.43.13 installée, un achat ventilé en deux parts d'après son ticket, puis « Ne plus ventiler ». Vérifié à l'écran : reste calculé, ajout et retrait d'une part, parts dépliées, double-clic sur une part, Bilan et Budget, confirmation du retrait, soldes et totaux inchangés. Base comparée avant et après : seule la date de modification de l'opération diffère.
**Pourquoi.** Demande de l'auteur avant la sortie du 01-01-2027.
**Reste.** Déplier une opération située en bas de la liste laisse des parts hors de vue (il faut faire défiler). Menu du clic droit : dernière entrée vue une fois sous la barre des tâches, à confirmer à la main. Non essayé : trois parts enregistrées, montant modifié, export, impression, annulation d'une suppression.

## 28-12-2026 — Préparation de la sortie : historique local nettoyé, captures refaites

**Fait.** Contrôle `--publication` : 1757 tests sur 1757. Une recherche à part, commit par commit, a trouvé le prénom de l'auteur dans trois commits pas encore publiés (deux lignes de ce journal, un commentaire), texte retiré depuis. Sur l'accord de l'auteur : dépôt entier sauvegardé (lot git vérifié), puis historique non publié réécrit, deux phrases changées ; arbres des branches identiques avant et après, 202 commits, auteurs, dates et messages inchangés ; nouvelle recherche : rien. Les identifiants des commits pas encore publiés ont changé depuis le 03-12-2026 : ceux cités plus bas sont les anciens. Quatre captures du site refaites avec la 1.43.13 (jeu inventé), regardées une par une.
**Pourquoi.** Un envoi sur GitHub aurait publié tout l'historique. Les captures montraient la 1.43.10 et le titre d'écran gris.
**Puis.** Notes de version validées par l'auteur. Partie anglaise du README complétée (ventilation, factures jointes, période au choix).
**Reste.** À la sortie : numéro dans le README, le site et Scoop. Rien poussé.

## 27-12-2026 — Les trois défauts des vérifications corrigés

**Fait.** Gel du code levé par l'auteur pour ces trois corrections. Tests d'abord (13, dans `tests/test_verifications_2026_12_27.py`, 12 vus en échec sur l'ancien code).
- **Impression du Bilan** : la place de chaque bloc est prise dans la page (`mapTo`) et non dans son parent ; « Ce mois-ci » et « Encours carte » s'impriment dans leur carte commune, une seule fois ; le détail de l'encours, réservé au survol à l'écran, est écrit sur le papier comme prévu.
- **Titre de l'écran** : couleur des titres, dans les deux thèmes.
- **Sauvegarde externe** : le dossier porte « (incomplète) » jusqu'à la fin de la vérification, et il est effacé en cas d'échec ; s'il ne peut pas l'être (clé retirée), le message le nomme et dit de le supprimer. Une clé pleine pendant la copie des factures ne montre plus une liste technique en anglais.
Suite complète : 1757 tests sur 1757. Feuille imprimée en PDF, regardée avant et après, sur une base inventée, écran clair et écran sombre.
**Pourquoi.** L'impression abîmée serait partie avec la sortie du 01-01-2027.
**Puis.** 1.43.13 construite et installée chez l'auteur. Contrôle avant livraison sans point bloquant, 1757 tests sur 1757 ; corrections retrouvées dans l'exe ; essai sur une copie, puis installation : 210 fichiers identiques à `dist`, titre « v1.43.13 », fermeture code 0, 747 fichiers de données inchangés. Réserve : `Pecule.exe.avant-1.43.13` seule, la précédente est à la Corbeille. Rien poussé.
**Reste.** La feuille d'un mois avec encours carte tient maintenant sur deux pages. Clé pleine simulée, pas essayée sur une vraie clé. Rien à reporter dans les deux autres applis : elles traitaient déjà la clé pleine depuis le 16-10-2026.

## 27-12-2026 — Vérifications laissées de côté par l'audit : trois défauts trouvés, rien corrigé

**Fait.** Écrans, fenêtres et infobulles relus en clair et en sombre ; 4 056 échéances de fin de mois ; débit différé sur trois calendriers de banque ; 116 sauvegardes et des bases de huit anciennes versions (1.10.0 à 1.41.28) rouvertes, contenu inchangé ; QIF, pièces jointes, période au choix ; base pleine simulée. Tout tient, sauf : (1) **impression du Bilan** : les tuiles sortent deux fois et les bandeaux « Ce mois-ci » et « Encours carte » sont tronqués ou absents, car `photos_du_bilan` prend leur position dans leur carte et non dans la page (depuis `9cf42d7`) ; (2) le titre des écrans est gris, la règle `QWidget#enteteEcran QLabel` l'emportant sur `QLabel#titreEcran` ; (3) une sauvegarde externe sur une clé pleine annonce bien l'échec, mais laisse un dossier incomplet.
**Pourquoi.** Demande de l'auteur : faire ce que l'audit n'avait pas vérifié.
**Reste.** Corriger (1) avant la sortie du 01-01-2027 : absent de la version publique, il partirait avec elle. Non vérifié : Linux, un vrai disque plein, l'installeur.

## 27-12-2026 — 1.43.12 : les cinq défauts de l'audit corrigés

**Fait.** Sur la branche `correctifs-audit-27-12-2026`, tests en échec d'abord (24). E1 : une opération saisie ou importée après un archivage, à une date déjà archivée, compte dans le solde, et le Bilan ne dit plus le contraire. E2 : une écriture coupée net ou une base occupée n'est plus annoncée « abîmée » ; Pécule revient à l'état d'avant, ou dit de ne rien remplacer. E3 : un changement ne recalcule que l'écran affiché (3 000 opérations : 0,06 à 0,12 s au lieu de 0,27 ; 20 000 : 0,35 à 0,75 s au lieu de 1,85). E4 : les libellés reçus par une fusion servent tout de suite. E5 : un guillemet jamais fermé dans un CSV n'avale plus les lignes suivantes. Notice complétée (§ 7). 1 744 tests sur 1 744 ; vrai démarrage essayé sur des bases inventées, interrompue puis occupée.
**Pourquoi.** Demande de l'auteur, d'abord sur une branche à part à cause du gel du 24-12.
**Puis.** Gel levé par l'auteur le même jour : branche réunie dans `main`, 1.43.12 construite et installée chez lui. Ancien et nouveau code comparés sur une copie des données : 130 comparaisons (3 comptes, avec et sans archives, tous les écrans), aucune différence. Installée : 210 fichiers identiques à `dist`, titre « v1.43.12 », ouverte et fermée deux fois (code 0), 747 fichiers de données inchangés. Réserve : `Pecule.exe.avant-1.43.12` seule, la précédente est à la Corbeille. Rien poussé.
**Reste.** Relire avant la sortie `notes-version-1.43.12.md` et le Lisez-moi, complétés. Un vrai CSV au guillemet oublié et une vraie coupure de courant n'ont pas été rencontrés, seulement reproduits. « Restaurer une sauvegarde » depuis Pécule reste une idée.

## 27-12-2026 — 1.43.11 : démarrage plus court, 1,75 s au lieu de 2,44 s

**Fait.** Trois causes corrigées. (1) Au lancement, seul le Bilan est rempli (`MainWindow(db, ecrans_a_la_demande=True)`, demandé par `main()` seulement) : les six autres vues l'étaient d'avance, alors que `refresh_current` les recharge à chaque ouverture ; « Opérations affichées » (Imprimer), seule action qui lit un écran sans l'ouvrir, le remplit d'abord. (2) Le repérage des étiquettes de `habillage.py`, appelé pour chacun des 25 000 événements de la construction, est en pause pendant celle-ci (`reperage_suspendu`). (3) `echeances_du_mois` écarte d'abord les opérations loin du mois demandé, et les libellés normalisés sont gardés en mémoire.
**Pourquoi.** Demande de l'auteur. Gel levé par lui pour ce seul changement, qui entre donc dans la sortie du 01-01-2027.
**Vérifié.** Ancien et nouvel exe lancés en alternance sur la même copie des données, médiane de 7 lancements hors le premier : fenêtre visible à 1,76 s au lieu de 2,44 s, prête à 1,85 s au lieu de 2,53 s. 17 tests dans `tests/test_demarrage_allege.py`, dont le contenu de chaque écran comparé mot à mot ; suite complète 1 716 sur 1 716 ; la même avec le nouveau mode forcé partout : 1 715, le seul échec venant du test lui-même (sa fenêtre témoin n'est plus une fenêtre pleine). Échéances de 2018 à 2027 calculées par l'ancien et le nouveau code : 705, identiques. Pilote : 5 écrans et 21 fenêtres, en clair et en sombre, sans erreur. Contrôle avant livraison : rien de bloquant.
**Puis.** Installée chez l'auteur le même jour : programme identique à `dist`, exe ouvert et fermé quatre fois sur la vraie base (titre « v1.43.11 », 1,75 s), 748 fichiers de données aux empreintes inchangées. Réserve : `Pecule.exe.avant-1.43.11` seule, la précédente est à la Corbeille.
**Reste.** 0,4 s part dans la lecture par Qt des polices de Windows (288 familles sur ce PC), dont 0,25 s au premier signe absent de la police courante (« ▸ », émojis) ; essayé dans un fil à part, sans gain : Python reste bloqué pendant ce temps. Remplacer les émojis des écrans par des icônes, déjà prévu, pourrait en gagner une partie. Non mesuré : la première ouverture après l'allumage du PC. Rien poussé.

## 26-12-2026 — 1.43.10 : un ticket ventilé compte pour un seul achat

**Fait.** Dans « Plus grosses dépenses » (Bilan et rapport du mois), un ticket réparti en trois parts affichait « 3 fois », comme trois passages au magasin ; il compte maintenant pour un achat et montre sa date. Total et catégories inchangés. Trois tests écrits d'abord et vus en échec (`tests/test_plus_grosses_depenses.py`), puis 1698 tests sur 1698. Notice : « Soldes des comptes » est sous la liste des comptes (elle disait à droite), et une phrase sur les tickets ventilés. Notes de version renommées `notes-version-1.43.10.md`.
**Pourquoi.** Défaut vu en préparant les écrans de la vidéo ; gel levé par l'auteur pour ces deux points, avant la sortie du 01-01-2027.
**Reste.** Installée chez l'auteur le 26-12-2026 : version lue sur l'exe (1.43.10), base inchangée (empreinte identique), correction retrouvée dans l'exe et lue dans sa fenêtre sur une base inventée. L'exe n'a pas été ouvert sur la vraie base. Contrôle avant livraison : rien de bloquant. Réserve : `Pecule.exe.avant-1.43.10` seule ; `.avant-1.43.9` à la Corbeille le même jour, à la demande de l'auteur. Un ticket ventilé seul n'a plus de détail au clic droit dans cette liste (réservé aux lignes « 2 fois » ou plus). Rien publié.
**Puis.** Captures du site refaites en 1.43.10 : celle des Opérations sortait triée par libellé, le tri personnel du PC, au lieu des plus récentes en haut. `outils/captures_promo.py` prend désormais les préférences d'une installation neuve et ne touche pas à celles du PC (test écrit d'abord et vu en échec, `tests/test_captures_promo.py`). Les trois autres captures ne changent que par le numéro affiché.
**Puis.** Vidéo de présentation refaite à la nouvelle allure (1 min 23, écoutée et validée par l'auteur) et posée dans `docs/media/`, avec ses deux affiches ; durée corrigée dans le README et le site. Vue et lue dans la page, en local. Musique prolongée ensuite jusqu'à la dernière image, à la demande de l'auteur (les trois dernières secondes étaient muettes), fin écoutée et validée. Rien publié.

## 26-12-2026 — Vitrine à la nouvelle allure : captures, README et site

**Fait.** Les quatre captures de `docs/media/` refaites en 1.43.9 sur la base inventée ; hauteur du Bilan portée à 1520 dans `outils/captures_promo.py` (la liste du bas était coupée). README : les onglets deviennent les cinq écrans du menu de gauche, les outils sont cités à leur place (« Mes données… », « Aide… », saisie et import en haut de l'écran). Site : mêmes corrections sur l'accueil, la confidentialité (français et anglais) et les cinq pages d'import ; deux cartes ajoutées, « Ventilation » et « Factures jointes ».
**Pourquoi.** La vitrine montrait encore l'allure de la 1.42.29, à six jours de la sortie du 01-01-2027.
**Reste.** Vidéo refaite ensuite (entrée du dessus). Le jour de la sortie : numéro de version dans le README et le site, manifeste Scoop. Notes de version écrites le même jour (`notes-version-1.43.9.md`), à relire par l'auteur ; le fichier changera de nom si le numéro change. La correction de la barre d'espace (4dad22c) y figure, et a été ajoutée à `Lisez-moi.txt`, où elle manquait (l'exemplaire installé avec l'exe du 18-12 ne l'a pas). Vus en passant, non corrigés : `DEVELOPPEMENT.md` parle encore d'onglets, et la notice place « Soldes des comptes » à droite de la liste des comptes (il est dessous). Rien publié.

## 18-12-2026 — 1.43.9 : bouton « Nouvelle » en doublon retiré de l'écran Opérations

**Fait.** Le bouton « ➕ Nouvelle » de la ligne d'actions de l'écran Opérations est supprimé : « Nouvelle opération » existe déjà en haut de la fenêtre (cadre moderne). Le message du tableau vide et la notice renvoient désormais à ce bouton du haut ; le raccourci Insert est gardé. « Virement », « Exporter », « Rapprocher des factures » et « Du … au … » restent. Test écrit d'abord et vu en échec (`tests/test_pas_de_doublon_nouvelle.py`, 4 tests) ; puis 1695 tests sur 1695.
**Pourquoi.** Remarque de Joseph : deux boutons pour la même chose.
**Reste.** Installée chez l'auteur le 18-12-2026 : exe construit sans le .bat ; version lue sur l'exe installé (1.43.9) ; `comptes.db` inchangée (empreinte identique) ; preuve dans l'exe : le texte « ➕ Nouvelle » n'est plus dans le module des Opérations, le message du haut y est, « Virement » aussi. Contrôle avant livraison : 1695 tests sur 1695, rien de confidentiel, ruff propre ; seuls « À VOIR » : le rappel « Échéances du mois » du pilote (normal sur ses données inventées) et le code non commité, commité ensuite en local (224c3c3). Réserve `Pecule.exe.avant-1.43.9` ; `Pecule.exe.avant-1.43.8` est à la Corbeille depuis le 18-12-2026, à la demande de l'auteur. **Pas vu à l'écran** : la fenêtre de l'exe installé n'a pas été ouverte (le rappel « Échéances du mois » bloque la fermeture sur les vraies données). Prévenir Joseph à la sortie du 01-01-2027.

## 18-12-2026 — 1.43.8 : portrait en photo et fermeture propre

**Fait.** `auteur.png` remplacé (même taille, 220 × 330) : une photo de l'auteur à son bureau, recadrée en 2/3 sur sa hauteur pour garder le visage centré. Même fichier dans les trois applis. Numéro passé à 1.43.8 ; la correction de fermeture du 17-12 (`fermer_proprement()`, `tests/test_fermeture_propre.py`) entre dans cet exe. Contrôle avant livraison : 1691 tests sur 1691, rien de confidentiel, ruff propre ; seul « À VOIR » de fond : le rappel « Échéances du mois » du pilote, normal sur ses données inventées. Tests de la fenêtre passés ; fenêtre dessinée hors écran, image bien affichée (le texte y apparaît en carrés : défaut connu du mode hors écran, sans rapport).
**Pourquoi.** Demande de l'auteur.
**Reste.** Installée chez l'auteur le 18-12-2026 : version de l'exe lue (1.43.8), `comptes.db` inchangée (empreinte identique), portrait vérifié dans `_internal`, réserve `Pecule.exe.avant-1.43.8` ; `Pecule.exe.avant-1.43.7` est à la Corbeille depuis le 18-12-2026 (la Corbeille de F: est presque pleine : 13 212 Mo pour 13 494 Mo de limite). Le titre de la fenêtre n'a pas été lu (le rappel « Échéances du mois » bloque la fermeture sur les vraies données). L'ancien portrait dessiné est gardé dans `F:\Projets\livrables\ancien-portrait-auteur\`.

## 17-12-2026 — Plantage à la fermeture : cause trouvée et corrigée

**Fait.** Le plantage du pilote à l'écran en fin de passage (« Fatal Python error: Aborted », `ucrtbase.dll`, 0xc0000409) touchait aussi Pécule lui-même : sur une sortie imitée de l'exe, 7 fermetures sur 150 plantaient quand des fenêtres secondaires avaient été ouvertes (0 sur 150 sinon). Cause, établie par la pile native capturée au moment de l'arrêt (26 fois la même) : le vrai `QDialog.exec()` de PySide6 6.11 fait passer la fenêtre secondaire sous la propriété de Python alors qu'elle garde la fenêtre principale pour parent ; laissées au ménage de fin de PySide6, la fenêtre principale était parfois détruite deux fois. Le filtre `_Reperage` de l'habillage n'y est pour rien (sans lui : 13 plantages sur 300). Correction : `fermer_proprement()` dans `app.py`, appelée après `app.exec()`, détruit la fenêtre principale et ses fenêtres filles tant que Python fonctionne normalement. Trois tests (`tests/test_fermeture_propre.py`), dont deux écrits d'abord et vus en échec ; puis 1691 tests sur 1691. Vérifié : 0 plantage sur 300 sorties imitées avec la correction. Le pilote corrigé de même : 96 passages sur 96.
**Pourquoi.** Le contrôle avant livraison affichait un BLOQUANT à tort, et l'exe pouvait planter après la fermeture de sa fenêtre. La sauvegarde du jour (faite au démarrage) et les saisies (enregistrées au fil de l'eau) n'étaient pas en danger.
**Reste.** Pas encore d'exe ni de commit. Le détail exact du mécanisme dans PySide6 n'est pas établi (défaut probable de PySide6, non signalé). Photovoltaïque et Recharges VE ferment de la même façon : à mesurer.

## 17-12-2026 — 1.43.7 construite et installée

**Fait.** Numéro passé à 1.43.7 : barre de défilement visible en clair comme en sombre, et catégorie tapée qui garde de nouveau sa casse. Contrôle avant livraison : 1688 tests sur 1688, rien de confidentiel, analyse du code propre, notice relue (rien à y changer) ; seul « À VOIR » : le rappel « Échéances du mois » du pilote, normal sur ses données inventées. `_etiquette_de_formulaire` lu dans le module `habillage` de l'exe construit, `buddy` absent. Installée ; base inchangée (même empreinte avant et après), titre lu sur une copie d'essai (« v1.43.7 »).
Le pilote à l'écran a fait échouer trois contrôles sur quatre : Python plante parfois en se fermant, après la fin du scénario (`ucrtbase.dll`, 0xc0000409, toutes pages et fenêtres ouvertes sans erreur). Ce plantage n'est pas nouveau : déjà vu le 13-12 et le 16-12 dans le journal de Windows, et sur 12 passages chacun, le code de la 1.43.6 plante 3 fois, celui de la barre de défilement 2 fois, la 1.43.7 aucune. Le quatrième contrôle est passé.
**Pourquoi.** Demande de l'auteur (« déploie juste chez moi »).
**Reste.** L'essayer à l'usage. Le plantage de fin du pilote reste à comprendre : il rend le contrôle avant livraison peu fiable.

## 17-12-2026 — Catégorie tapée : la casse est de nouveau gardée

**Fait.** Depuis l'habillage moderne (1.43.x), taper « Alimentation » puis Entrée dans les fenêtres Opération, Reclasser, Règle et Récurrence redonnait « ALIMENTATION » quand ce nom existait déjà en capitales. Cause : le repérage des étiquettes de formulaire (`_Reperage`, `ui/habillage.py`) demandait à chaque étiquette son « copain » (`buddy()`) pendant l'affichage ; cet appel rendait inutilisable pour Python la case de saisie de la liste voisine, et `garder_la_frappe` se croyait sur une fenêtre détruite. L'étiquette est maintenant reconnue à sa place dans le formulaire (`QFormLayout`, rôle étiquette), et `garder_la_frappe` relit la case à chaque changement. Cinq tests écrits d'abord et vus en échec (`test_case_de_saisie_reste_utilisable_apres_l_affichage`, `test_categorie_garde_sa_casse_avec_l_habillage`) ; puis 1688 tests sur 1688. Saisie rejouée sur le vrai écran avec l'habillage : la casse est gardée.
**Pourquoi.** `tests/test_categorie_garde_la_casse.py` passait seul et échouait après un test qui posait le thème : ce n'était pas un effet de test, l'appli avait le défaut au vrai démarrage.
**Reste.** Rien.

## 17-12-2026 — Barre de défilement visible, en clair comme en sombre

**Fait.** La poignée de la barre de défilement (« ascenseur ») prend la couleur du contour des cases à cocher : `#8A919C` en sombre, `#6F7885` en clair, le gris discret au survol. Gouttière transparente, 14 px de large comme avant, plus de flèches aux deux bouts. Une règle `QScrollBar` dans `ui/habillage.py` (`style_ascenseurs()`), la même dans toutes les applis. Test `tests/test_theme_ascenseur.py` écrit d'abord et vu en échec (1,30 pour 1 sur la page en sombre, 1,09 en clair).
**Pourquoi.** L'auteur ne voyait pratiquement plus la barre en mode sombre. Fusion peignait la poignée de la couleur des cartes, un peu plus foncée que sa gouttière. La charte des applis veut 3 pour 1 pour ce qu'on clique.
**Reste.** Rien de déployé : la correction entrera dans le prochain exe.

## 16-12-2026 — 1.43.6 construite et installée

**Fait.** Numéro passé à 1.43.6 (date à soulignés dans le nom des factures). Contrôle avant livraison : 1680 tests sur 1680, rien de confidentiel, analyse du code propre ; seul « À VOIR » : le rappel « Échéances du mois » du pilote, normal sur ses données inventées. Nouvelle lecture de la date lue dans le module `pieces` de l'exe construit. Installée ; base inchangée (même empreinte avant et après), titre lu sur une copie d'essai (« v1.43.6 »).
**Pourquoi.** Demande de l'auteur, avant le gel du 24-12.
**Reste.** L'essayer à l'usage.

## 16-12-2026 — Factures : date lue aussi avec des soulignés

**Fait.** « Rapprocher des factures » lit maintenant une date écrite `2026_03_01` dans le nom du fichier, comme `2026-03-01` (le même séparateur deux fois ; une date impossible reste refusée) ; le magasin, avant la date, est lu lui aussi. Notice mise à jour. Test écrit d'abord et vu en échec (`test_lire_nom_date_avec_soulignes`), puis 1680 tests sur 1680 ; ruff propre. Commit local, pas d'exe.
**Pourquoi.** Une facture nommée `Amazon_2026_12_…` était ignorée sans un mot, et le magasin avec elle ; le fichier a dû être renommé à la main pour être joint.
**Reste.** Entrera dans le prochain exe.

## 16-12-2026 — 1.43.5 construite et installée

**Fait.** Numéro passé à 1.43.5 (petits défauts du contrôle à la main, colonne « Date opér. » retirée de l'écran Catégories). Contrôle avant livraison : 1679 tests sur 1679, rien de confidentiel, analyse du code propre ; seul « À VOIR » : le rappel « Échéances du mois » au démarrage du pilote, normal sur ses données inventées. `COL_DATE_OP` lu dans le module Catégories de l'exe construit. Installée ; base inchangée (même empreinte avant et après), titre lu sur une copie d'essai (« v1.43.5 »).
**Pourquoi.** Demande de l'auteur, avant le gel du 24-12.
**Reste.** L'essayer à l'usage.

## 16-12-2026 — Catégories : la colonne « Date opér. » est masquée

**Fait.** Le tableau de droite de l'écran Catégories ne montre plus que la date de valeur (sur laquelle il est trié) ; « Date opér. » est masquée comme l'était déjà « Catégorie ». Test écrit d'abord et vu en échec (`tests/test_categories_sans_date_operation.py`), test des largeurs adapté, Notice mise à jour ; 1679 tests sur 1679. Vu à l'écran sur une copie de la base. Dans la base de l'auteur, une catégorie saisie en minuscules est renommée avec sa majuscule, puis « Banque et assurances » est séparée en « Banque » et « Assurance » (opérations, règles auto, récurrences et budget), quelques opérations laissées à part pour qu'il les revoie ; nombre et somme des opérations inchangés, copie de la base gardée avant chaque étape. Le code n'est pas touché : la catégorie « Banque et assurances » reste proposée aux autres utilisateurs. Pas d'exe.
**Pourquoi.** Demande de l'auteur ; c'était aussi la piste notée pour donner de la place au panneau de droite à 1280 px.
**Reste.** Construire et installer ; refaire le même renommage sur l'autre poste, à la main.

## 16-12-2026 — Les six petits défauts du contrôle à la main sont corrigés

**Fait.** Colonnes de texte : avec de la place de reste (Libellé à 45 caractères ou entier), une sous-catégorie coupée par le plafond retrouve son texte entier (« Boulangeries-… » dans Catégories, même en grand). Aperçu du rapport du mois et Recherche globale ouverts plus grands (920 × 820, 1280 × 700), jamais plus de 90 % de l'écran (`taille_dans_l_ecran`). Bilan, paiements en plusieurs fois : « du 05/01 au 05/04 » au lieu de la suite des dates (Notice mise à jour). « Générer les échéances » : « Créer les opérations » grisé quand rien n'est coché. Messages « PDF enregistré », « Données exportées » et export CSV : chemin avec des antislashs. « Importer un relevé » et « Fusionner un export » rouvrent le dernier dossier choisi, retenu dans les préférences comme le thème (Téléchargements, Documents la première fois). 15 tests écrits d'abord (`tests/test_petits_defauts_16_12.py`, 14 vus en échec, le quinzième garde le plafond à l'étroit), un ancien test adapté au nouveau format des dates ; 1678 tests sur 1678. Captures avant / après, clair et sombre, vraies polices. Contrôle avant livraison : rien de confidentiel, analyse du code propre. Commit local 6f613de, pas d'exe.
**Pourquoi.** Petits défauts du rapport du 16-12, avant le gel du 24-12.
**Reste.** Écran Catégories dans une fenêtre de 1280 px : le panneau de droite manque de place pour ses colonnes (Libellé « CB … », Type « Carte … ») ; c'était déjà le cas avant, à proposer (par exemple masquer « Date opér. », l'écran compte à la date de valeur). Construire et installer.

## 16-12-2026 — 1.43.4 construite et installée

**Fait.** Numéro passé à 1.43.4 (les six défauts moyens du contrôle à la main). 1663 tests sur 1663 ; contrôle avant livraison : rien de confidentiel, analyse du code propre. Les nouvelles fonctions (`_ceder_au_libelle`, `nom_des_categories`, `regle_qui_s_applique`, `style_menus_et_listes`) lues dans l'exe construit. Installée ; base inchangée (même empreinte avant et après), titre lu sur une copie d'essai (« v1.43.4 »).
**Pourquoi.** Demande de l'auteur, avant le gel du 24-12.
**Reste.** L'essayer à l'usage, en demi-écran surtout ; pilote à l'écran non lancé ; petits défauts du rapport.

## 16-12-2026 — Les six défauts moyens du contrôle à la main sont corrigés

**Fait.** Opérations : à l'étroit, Catégorie et Type cèdent la place au Libellé (30 caractères au moins, puis la Catégorie pas plus large qu'un Libellé coupé), recalculé quand la fenêtre change de largeur ; vu en image à 1064 et 820 px, vraies polices : 236 px chacun à 1064 px au lieu de ~135 pour le Libellé. Saisie : la sous-catégorie proposée est la plus récente de la catégorie retenue, et la règle auto du libellé passe avant l'historique. Plus grosses dépenses : une ligne regroupée nomme ses catégories dans le rapport du mois (« Shopping, Loisirs »), pastille grise dans le Bilan. Chercher les doublons : rien n'est coché d'avance. Clic droit : « Pointer » n'est plus proposé sur une opération pointée (ni « Dépointer » sur une non pointée). Allure moderne : palette de Qt aux gris neutres (le crème et le brun restaient dans les menus, la liste de suggestion, les boutons ordinaires), menus et liste de suggestion au fond des cartes, barre « Annuler la suppression » aux coins de 8 px avec un bouton blanc ; vu en clair et en sombre. Notice : doublons et plus grosses dépenses. 24 tests écrits d'abord et vus en échec (`tests/test_defauts_moyens_16_12.py`), cinq anciens tests adaptés au nouveau comportement, puis 1663 tests sur 1663. Contrôle avant livraison (sans exe) : confidentialité et analyse du code propres. Commit local 66785f7, pas d'exe.
**Pourquoi.** Défauts moyens du rapport du 16-12, avant le gel du 24-12. Les encadrés d'aide gardent le jaune et la barre d'annulation l'orange : ce sont des couleurs de sens de la charte.
**Trouvé en passant.** En créant la liste de suggestion dès l'ouverture de la saisie, les tests s'arrêtaient sur « Fatal Python error: Aborted » : le nettoyage des tests détruisait cette liste, puis son QCompleter la détruisait à nouveau. Corrigé dans `conftest.py`. Piste, non vérifiée, pour l'arrêt identique du pilote à l'écran.
**Reste.** Construire, installer et essayer dans la vraie fenêtre ; vérifier si le pilote à l'écran détruit lui aussi les fenêtres une à une ; colonne Type coupée (« Carte … ») même avec de la place, défaut ancien.

## 16-12-2026 — 1.43.3 construite et installée

**Fait.** Numéro passé à 1.43.3 (corrections du contrôle à la main et tri des Opérations retenu). Contrôle avant livraison : 1639 tests sur 1639, analyse du code propre, rien de confidentiel repéré. Installée ; titre lu (« v1.43.3 »), base inchangée.
**Pourquoi.** Demande de l'auteur, avant le gel du 24-12.
**Reste.** L'essayer à l'usage ; les défauts moyens du contrôle.

## 16-12-2026 — Les quatre autres défauts du contrôle à la main sont corrigés

**Fait.** L'erreur à la fermeture d'une saisie (`retablir`) ne se produit plus. « Ventiler » grandit avec les parts et Entrée enregistre. Avant de supprimer une opération, la question la nomme. Le Prévisionnel ne compte plus une échéance déjà saisie ou passée en banque. L'import d'un CSV garde un nom de catégorie déjà employé (« Banque » reste « Banque »). Tests écrits d'abord, puis 1639 tests sur 1639. Fenêtres « Suggérer » et « Ventiler » vues sur des données inventées. Notice mise à jour. Pas d'exe.
**Pourquoi.** Avant le gel du 24-12. « Supprimer » reste le bouton par défaut pour une opération : la suppression s'annule d'un clic (choix déjà en place, gardé par un test).
**Reste.** Construire, installer et essayer dans la vraie fenêtre ; les défauts moyens du contrôle.

## 16-12-2026 — Le script des captures de la vitrine refonctionne

**Fait.** `outils/captures_promo.py` cherchait encore les anciens onglets et s'arrêtait en erreur depuis la nouvelle allure ; il passe par les boutons du menu de gauche. Test ajouté (vu en échec avant), puis 1631 tests sur 1631.
**Pourquoi.** Il fallait une capture à montrer, et il servira à la vitrine de la sortie.
**Reste.** Refaire les images de `docs/media/` avant la sortie (elles montrent l'ancienne allure).

## 16-12-2026 — Le tri des Opérations est retenu d'une ouverture à l'autre

**Fait.** La colonne et le sens du tri choisis dans les Opérations sont repris au lancement suivant ; sans choix, date de valeur, la plus récente en haut, comme avant. Réglage gardé avec les préférences d'affichage (hors de `comptes.db`, donc ni exporté ni fusionné). Tests écrits d'abord (6, dont un par un vrai clic sur l'en-tête ; le tri était bien oublié avant), puis 1630 tests sur 1630. Notice mise à jour. Pas d'exe.
**Pourquoi.** Demande d'un utilisateur, qui préfère les plus récentes en bas.
**Reste.** Construire, installer et essayer dans la vraie fenêtre ; les autres écrans ne retiennent pas leur tri.

## 16-12-2026 — Les deux outils de catégories ne défont plus un classement choisi

**Fait.** « Suggérer des catégories » ne propose plus que pour les opérations « Non classé » ou sans catégorie, jamais une catégorie masquée. « Nettoyer les catégories » montre une liste à cocher : seules les différences d'écriture (et les rubriques « à catégoriser » d'un relevé) sont cochées, les regroupements non. Dans les deux fenêtres, Entrée annule. Tests écrits d'abord (7, vus en échec), puis 1624 tests sur 1624. Notice mise à jour. Pas d'exe.
**Pourquoi.** Défaut n° 1 du contrôle à la main.
**Reste.** Voir les deux fenêtres à l'écran ; construire et installer ; l'import d'un CSV regroupe encore « banque » et « assurances » sous « Banque et assurances » ; les quatre autres défauts à corriger avant le gel.

## 16-12-2026 — Contrôle de la 1.43.2 à la main

**Fait.** Parcours des écrans et des fenêtres sur une copie isolée (programme et données), sans toucher au code. Contrôle avant livraison : 1617 tests sur 1617, analyse du code propre, rien de confidentiel repéré. Import d'un relevé inventé puis réimport (doublons bien ignorés), export puis fusion (rien de repris). Base d'usage inchangée (empreinte comparée).
**Défauts à corriger avant le gel du 24-12.** « Nettoyer les catégories » et « Suggérer des catégories » ramènent des catégories choisies vers les catégories d'origine (suggestions toutes cochées, « Appliquer » par défaut, sans annulation) ; erreur `retablir` dans `dialogs.py` (QLineEdit déjà détruit), reproduite à la destruction d'une fenêtre de saisie, chemin exact non établi ; « Ventiler » : lignes écrasées à la troisième part, Entrée qui ajoute une part ; suppression d'une opération : « Supprimer » par défaut ; Prévisionnel : échéances déjà saisies encore comptées.
**Défauts moyens.** Colonne Libellé écrasée en demi-écran et en texte « Très grande » ; sous-catégorie proposée d'après tout l'historique ; ligne regroupée des plus grosses dépenses à une seule catégorie ; doublons tous cochés d'avance ; « Pointer » proposé sur une opération pointée ; tons de l'ancienne allure dans les menus et encadrés.
**Pourquoi.** Demande de l'auteur avant la sortie du 01-01-2027.
**Reste.** Aucun défaut corrigé. Non couvert : sauvegarde externe, impression, import CSV et OFX, factures, application des outils de mise au propre, Linux.

## 16-12-2026 — Nouveau portrait dans « À propos de l'auteur » (1.43.2)

**Fait.** `auteur.png` remplacé (même taille, 220 × 330) : le personnage dessiné travaille, souris et clavier. Aucun changement de code. Fenêtre affichée et tests de la fenêtre passés.
**Pourquoi.** Portrait choisi par l'auteur, commun aux trois applications.
**Puis.** Version 1.43.2 construite et installée dans le dossier d'usage ; fichiers de données inchangés (empreintes comparées).
**Puis.** README : lien Instagram passé à `@applis.gratuites` (compte renommé par l'auteur). Exe d'avant la 1.43.1 à la Corbeille.
**Reste.** Rien de publié : le portrait sortira avec la prochaine version publique.

## 13-12-2026 — 1.43.0 : la nouvelle allure entre dans la version normale

**Fait.** Décision de l'auteur : la nouvelle allure est installée chez lui tout de suite et sortira le 01-01-2027 (elle devait d'abord rester à part jusqu'après cette sortie). Branche `essai-design-moderne` réunie dans `main` sans conflit (2020457) ; la branche ne touche ni à la base ni au format des fichiers. Version 1.43.0 (7dda716) : titre de la fenêtre sans « (essai moderne) » (test réécrit d'abord et vu en échec) ; Lisez-moi : la nouvelle allure en tête des nouveautés, « écran » et « bandeau de gauche » au lieu de « onglet » et « menu de gauche », clic droit du Bilan sur « Répartition des dépenses » (la liste « Dépenses par catégorie » n'existe plus ; le clic droit y était passé le 10-12). Scénario du pilote à l'écran adapté au nouveau cadre (écrans par leurs boutons, chaque ligne des listes Imprimer…, Mes données…, Mettre au propre et Aide…) : 26 passages sur 26 en clair et en sombre.
**Pourquoi.** L'auteur veut la nouvelle allure dès maintenant chez lui et dans la sortie du 01-01-2027.
**Installé.** 1.43.0 construite (numéro, nouveau bandeau et absence de la marque d'essai retrouvés dans les modules de l'exe ; icônes et module SVG de Qt présents), installée dans le dossier de l'auteur : copie complète de l'ancien programme gardée à part, ancien exe renommé `Pecule.exe.avant-1.43.0`, base identique avant et après (empreinte SHA-256). Lancée sur les vraies données : titre « Pécule — v1.43.0 — Compte courant », nouveau bandeau, sauvegarde du jour faite ; refermée comme par la croix.
**Puis 1.43.1.** Vu sur la capture de la 1.43.0 : le Bilan proposait encore « Voir l'onglet Budget ». Test écrit d'abord (`tests/test_textes_nouvelle_allure.py` : aucune chaîne affichée du code ne dit « onglet » ou « menu de gauche » ; vu en échec sur huit messages : Bilan, Catégories (deux), Opérations (trois bulles), message d'une récurrence créée, message des échéances générées, ces deux derniers citant encore « 🔮 Prévisionnel » et « 📋 Opérations »). Tous disent « écran » ou « bandeau de gauche ». 1617 tests sur 1617. Contrôle avant livraison : tout bon sauf le pilote à l'écran, voir plus bas. 1.43.1 construite (numéro et « Voir l'écran Budget » retrouvés dans les modules de l'exe), installée chez l'auteur (ancien exe renommé `Pecule.exe.avant-1.43.1`, base identique avant et après), lancée sur les vraies données : « Voir l'écran Budget » lu à l'écran, fermeture propre (code de sortie 0), sauvegarde du jour présente.
**Problème ouvert.** Le pilote à l'écran passe toutes ses étapes (5 écrans, 21 fenêtres, en clair et en sombre), mais le programme de test s'arrête parfois sur « Fatal Python error: Aborted » en se terminant, sans ligne de Python en cause (1 fois sur 6, puis 1 fois sur 3, en sombre). Le module SVG de Qt (icônes) est nouveau dans la liste des modules chargés. L'exe, lui, se ferme proprement : 5 fois sur 5 sur une base inventée, et sur les vraies données. Cause non trouvée : à chercher avant le gel du 24-12.
**Reste.** Avant le gel du 24-12 : README, site, captures et vidéo montrent l'ancienne allure (la vidéo du 12-12 aussi) ; émojis encore à l'intérieur des écrans ; plantage du pilote à la sortie ; essai de l'auteur à l'usage. L'exe d'essai, son raccourci et deux anciens exe sont à la Corbeille (accord de l'auteur) ; le dossier de travail de la branche `essai-design-moderne` aussi ; la branche reste, déjà réunie.

## 13-12-2026 — Essai moderne : cadre de la fenêtre, écrans dans le bandeau (branche à part)

**Fait.** Branche `essai-design-moderne`, après un avant / après accepté par l'auteur (maquette du cadre autour d'une vraie capture du Bilan, données inventées, clair et sombre, dans `F:\Projets\livrables\design-moderne\cadre\`). Correction de `main` (d8c529b, saisie du montant) fusionnée d'abord dans la branche. Puis un commit local (f298b28) : les cinq écrans quittent les onglets pour le bandeau de gauche (pile d'écrans, un bouton enfoncé à la fois, Ctrl+Tab et Ctrl+Maj+Tab gardés) ; en haut de chaque écran, son titre, la phrase qui dit ce qu'il contient, et à droite « Importer un relevé » et « Nouvelle opération » (bouton bleu) ; la barre de période dessous ; outils regroupés en « Outils » (Rechercher, Imprimer…, Mes données…) et « Réglages » (Règles auto, Mes comptes, Paramètres, Aide…) ; choix du compte et « Soldes des comptes » en haut du bandeau ; barre d'état discrète ; bandeau blanc de 232 px. Icônes Lucide (16, licence ISC, et MIT pour celles venues de Feather ; fichier `icones/LICENCE-Lucide.txt`) téléchargées depuis le dépôt officiel et relues (aucun programme ni lien dedans), dessinées dans la couleur du thème par le module SVG de Qt (`comptesbudget/ui/icones.py`), embarquées par `Construire-Exe.bat` et `construire_linux.sh`. Trois teintes `moderne_choisi_*` et `moderne_survol` dans `theme.py` (texte bleu à 5,6 pour 1 en clair, 6,2 en sombre). Plus d'émoji dans le cadre ni dans ses listes. Notice : « écran » au lieu de « onglet », « bandeau de gauche » au lieu de « menu de gauche », § 3 et tableau du § 6 refaits ; une quinzaine de messages alignés (« Importer un relevé, en haut de l'écran »…). Trois défauts vus sur captures et corrigés : bouton « Nouvelle opération » resté blanc (règle de style trop faible) ; icônes des boutons à liste décalées de 10 px (Qt réserve la place de sa flèche dès qu'un menu est attaché : la liste s'ouvre désormais au clic, flèche dessinée à part) ; textes superposés dans la Répartition, effet du script de capture seul (`main` le montre aussi dans les mêmes conditions). Tests écrits d'abord et vus en échec (`tests/test_cadre_moderne.py`, 25 cas, dont la largeur mesurée avec les vraies polices de Windows : 1 214 px de largeur minimale pour 1 280, bandeau de 643 px pour 689 sur un portable) ; une douzaine d'anciens tests réécrits pour décrire le nouveau cadre. 1614 tests sur 1614. Recherche des mots interdits refaite à la main sur le changement : rien trouvé. Exe d'essai reconstruit (titre inchangé, « v1.42.42 (essai moderne) »), lancé d'abord sur une base inventée (capture : icônes, bouton bleu, bandeau), puis recopié (programme seul, base de l'essai identique avant et après) et lancé sur la copie des données de l'auteur : il démarre, les boutons du cadre sont lus à l'écran, refermé normalement.
**Pourquoi.** Oubli relevé par l'auteur le 12-12 : seuls les écrans avaient été modernisés. Décisions du 12-12 (écrans dans le bandeau, icônes Lucide) appliquées.
**Puis.** L'auteur valide cette allure comme nouvelle allure commune de ses applis (13-12-2026). Le trait fin des cartes, trop pâle pour la règle de contraste (1,15 pour 1 sur le fond en clair, 1,36 en sombre, pour 1,4 exigé), est foncé à sa demande : 1,45 et 1,70 (53029fd ; test écrit d'abord et vu en échec ; 1616 tests sur 1616 ; avant / après et zoom en clair et en sombre dans `livrables\design-moderne\cadre\`, `trait-*.png`). Exe d'essai reconstruit, nouvelle couleur retrouvée dans son module, recopié (base de l'essai identique avant et après), lancé et refermé normalement.
**Reste.** Les émojis à l'intérieur des écrans (tuiles du Bilan, boutons des Opérations…) n'ont pas été touchés. Les listes « Imprimer… », « Mes données… », « Aide… » n'ont pas été ouvertes dans l'exe (l'outil ne clique pas dans une fenêtre passée au premier plan). Rien n'en passe sur `main` avant la sortie du 01-01-2027.

## 12-12-2026 — Saisie d'une opération : montant remplacé au clic, Entrée passe au libellé

**Fait.** Deux gênes signalées par un utilisateur, reproduites par un test avant correction (`tests/test_saisie_clic_entree.py`, 3 cas, 2 en échec avant). En arrivant dans un champ de montant (clic ou Tab), tout le montant est sélectionné : le premier chiffre tapé le remplace ; cela vaut pour tous les champs de montant (`MontantSpinBox`). Dans « Nouvelle opération », Entrée après le montant passe au libellé tant qu'il est vide, au lieu d'enregistrer et de le réclamer ; libellé rempli, Entrée enregistre comme avant. 1501 tests sur 1501.
**Pourquoi.** Un clic dans « 0,00 € » laissait le curseur dans le zéro et les chiffres étaient refusés.
**Reste.** Pas essayé à la main dans la fenêtre ni dans un exe ; pas d'exe construit, version inchangée. Pour la sortie du 01-01-2027.

## 12-12-2026 — Essai moderne : habillage commun des fenêtres secondaires (branche à part)

**Fait.** Branche `essai-design-moderne`, option A choisie par l'auteur après un avant / après de « Nouvelle opération » : un seul habillage pour les 29 fenêtres secondaires et les boîtes de message (6c2f854). Nouveau module `comptesbudget/ui/habillage.py`, posé par `appliquer_theme` : fond blanc, étiquettes des formulaires en gris (reconnues au champ qu'elles nomment), titres et explications foncés, cases aux coins arrondis, petites flèches fines dessinées au démarrage (PNG, aucun module d'image en plus dans l'exe), bouton principal en bleu plein (gris quand il est désactivé), tableaux et zones défilantes au fond de la fenêtre, en-têtes gris sans relief. Chaque règle vise `QDialog` : les écrans principaux ne changent pas. Couleurs du bouton dans `theme.py` (`moderne_principal…`, texte blanc à 4,9 pour 1). Passe de captures de toutes les fenêtres, avant / après et clair / sombre (données inventées, planches dans `F:\Projets\livrables\design-moderne\dialogues\`) : sept défauts trouvés et corrigés, chacun avec un test écrit avant (titres pâles, cases non cochables plus grisées, petits boutons ‹ › et ✕ sans texte, bouton désactivé resté bleu, case Note non habillée, tableaux au fond brun en sombre, fond ivoire puis barre de défilement aplatie dans « Catégories proposées »). La suite a aussi attrapé l'aperçu du rapport mensuel qui prenait la couleur de texte du sombre : les grandes zones de texte sont hors de l'habillage. `tests/test_habillage_fenetres.py`, 16 cas ; `conftest.py` retire l'habillage après chaque test. 1585 tests sur 1585 ; `ruff --select F` propre. Exe d'essai reconstruit, code retrouvé dans son module, recopié (base de l'essai identique avant et après), lancé : écran principal inchangé, refermé normalement.
**Pourquoi.** Suite de l'essai moderne : les cinq écrans principaux étaient faits, les fenêtres secondaires gardaient l'ancienne allure.
**Reste.** Aucune fenêtre secondaire n'a été ouverte dans l'exe lui-même (il s'ouvre au premier plan, et l'outil refuse alors d'y cliquer) : à regarder par l'auteur dans l'essai, en particulier la saisie d'une opération et les Paramètres. Les fenêtres grandissent un peu (« Nouvelle opération » : de 502 à 556 px de haut) ; non essayé sur un petit écran. La boîte du tout premier lancement (choix Clair ou Sombre) reçoit l'habillage mais n'a pas été capturée. Recherche des mots interdits refaite à la main sur `git diff main` et les messages de commit : rien trouvé. **Oubli relevé par l'auteur le même jour : le cadre de la fenêtre** (bandeau de gauche, barre du haut, onglets, barre d'état) n'a pas été modernisé. Décisions : les cinq écrans passent dans le bandeau de gauche, icônes Lucide (licence ISC) à la place des émojis. Travail remis à plus tard, plan de reprise dans `livrables\design-moderne\suite-cadre-de-la-fenetre.md`.

## 12-12-2026 — Essai d'un design moderne sur l'écran Prévisionnel (branche à part)

**Fait.** Branche `essai-design-moderne`, sur le modèle des Catégories (5619c05) : fond gris pâle, deux cartes blanches aux coins arrondis, poignée de séparation invisible. En haut « Opérations récurrentes » avec, en gris, « Double-cliquez sur une ligne pour la modifier », et à droite les boutons Nouvelle opération récurrente, Modifier, Supprimer, Pré-remplir depuis l'historique (noms inchangés, ceux que cite la notice). En bas « Prévisions des 12 prochains mois » avec, en gris, ce qu'elles sont, et à droite Sauter cette échéance et Générer les échéances du mois. Tableaux sans quadrillage, en-têtes gris sans relief. Le total (occurrences, entrées, sorties, net) passe de l'encadré bleu à une ligne en bas de la carte des prévisions, sous un trait fin ; son texte ne change pas, sauf l'icône du début retirée. Les fonctions de carte, de tableau et de titre sont reprises de l'écran Catégories. Défaut vu sur l'aperçu avec les vraies polices et corrigé : les boutons d'un en-tête se touchaient (la ligne héritait de l'espacement nul de la carte) ; test d'abord. Tests écrits d'abord et vus en échec (`tests/test_previsionnel_moderne.py`, 20 cas, dont la largeur « moitié d'écran » de 1064 px et le thème sombre). 1568 tests sur 1568 ; `ruff --select F` propre. Aperçus clair et sombre à 1064 et 1500 px (données inventées) dans `F:\Projets\livrables\design-moderne\`. Exe d'essai reconstruit, nouveau code retrouvé dans son module, recopié (base de l'essai identique avant et après), lancé : le Prévisionnel s'affiche sur la copie des données de l'auteur, rien de coupé dans les titres ni les boutons ; refermé normalement.
**Pourquoi.** Dernier écran à moderniser dans l'essai (Bilan, Opérations, Budget, Catégories déjà faits), en parallèle de la sortie du 01-01-2027, qui ne reçoit rien de cette branche.
**Reste.** À 1280 px, un libellé long reste coupé dans le tableau des récurrentes (marges des cartes, comme aux Catégories). Avis de l'auteur sur l'écran vu en vrai dans l'essai. Tous les écrans principaux sont faits : restent les fenêtres secondaires (dialogues, assistants) et la décision de l'auteur sur la suite de la branche. Recherche des mots interdits refaite à la main sur `git diff main` et les messages de commit : rien trouvé. **Oubli relevé par l'auteur le même jour : le cadre de la fenêtre** (bandeau de gauche, barre du haut, onglets, barre d'état) n'a pas été modernisé. Décisions : les cinq écrans passent dans le bandeau de gauche, icônes Lucide (licence ISC) à la place des émojis. Travail remis à plus tard, plan de reprise dans `livrables\design-moderne\suite-cadre-de-la-fenetre.md`.

## 12-12-2026 — Pécule : nouvelle vidéo publiée sur YouTube

**Fait.** Vidéo animée (version 1.42.29, données inventées) publiée en public sur la chaîne : https://youtu.be/cmz0G_9_X-g . Copie allégée à 8,5 Mo pour l'envoi ; droits d'auteur : aucun problème détecté ; titre de la précédente, description reprise avec « la plupart des opérations » au lieu de « chaque opération ».
**Pourquoi.** Demande de l'auteur.
**Puis.** Ancienne vidéo (gImyjw7rEQA) passée en « non répertoriée » sur son accord : la chaîne montre trois vidéos, dont la nouvelle de Pécule. Liens des descriptions devenus cliquables après la validation faite par l'auteur sur YouTube (vérifié sur la nouvelle vidéo).
**Reste.** Vidéo du site et du README inchangée. Lien à ajouter au README et au site à la sortie du 01-01-2027.

## 11-12-2026 — Essai d'un design moderne sur l'écran Catégories (branche à part)

**Fait.** Branche `essai-design-moderne`, d'après un avant / après accepté par l'auteur (aperçus avec des données inventées, en clair et en sombre). Deux commits locaux : fond gris pâle, les deux tableaux posés chacun dans une carte blanche aux coins arrondis, sans quadrillage, une ligne sur deux grisée, en-têtes gris sans relief, liste des catégories aux lignes un peu plus hautes, poignée de séparation invisible (3d4f6c5) ; titres posés sur les cartes : « Catégories » avec, en gris, « Cliquez sur une catégorie pour voir ses opérations », et à droite le nom de la catégorie choisie en titre, le nombre d'opérations et le total en gris dessous ; « Recatégoriser toutes ces opérations… » en haut à droite de sa carte (nom inchangé, celui que cite la notice), « Catégories proposées… » en bas de la sienne ; note sur la date en gris discret (773e0e7). Les styles se lisent à la création de l'écran, pas au chargement du module : sinon le sombre aurait gardé les couleurs du clair. Défaut vu sur l'aperçu avec les vraies polices et corrigé avant le commit : une liste réduite à 280 px coupait « Restaurants & Sorties » ; elle garde 300 px, et la place d'une fenêtre agrandie va au libellé des opérations. Tests écrits d'abord et vus en échec (`tests/test_categories_moderne.py`, 13 cas ; celui du thème sombre écrit juste après sa correction). 1548 tests sur 1548 ; `ruff --select F` propre. Fenêtre entière à 1280 px : pas de défilement de côté, largeur minimale inchangée (1110 px) ; ligne choisie lisible en clair et en sombre (montants en blanc sur le bleu). Exe d'essai reconstruit, nouveau code retrouvé dans son module, recopié (base de l'essai identique avant et après), lancé : l'écran Catégories s'affiche sur la copie des données de l'auteur, rien de coupé ; refermé normalement.
**Pourquoi.** Suite de l'essai moderne (Bilan, Opérations, Budget), en parallèle de la sortie du 01-01-2027, qui ne reçoit rien de cette branche.
**Reste.** À la largeur minimale (1110 px), le tableau des opérations d'une catégorie a une barre de défilement de côté ; c'était déjà le cas avant (vérifié sur l'écran d'avant). À 1280 px, le libellé des opérations reste coupé comme avant, un peu plus court (marges des cartes). Avis de l'auteur sur l'écran vu en vrai dans l'essai. Écran encore à moderniser : Prévisionnel. Recherche des mots interdits refaite à la main sur `git diff main` et les messages de commit : rien trouvé. **Oubli relevé par l'auteur le même jour : le cadre de la fenêtre** (bandeau de gauche, barre du haut, onglets, barre d'état) n'a pas été modernisé. Décisions : les cinq écrans passent dans le bandeau de gauche, icônes Lucide (licence ISC) à la place des émojis. Travail remis à plus tard, plan de reprise dans `livrables\design-moderne\suite-cadre-de-la-fenetre.md`.

## 11-12-2026 — Essai d'un design moderne sur l'écran Budget (branche à part)

**Fait.** Branche `essai-design-moderne`, d'après un avant / après accepté par l'auteur (aperçus avec des données inventées, en clair et en sombre). Deux commits locaux : fond gris pâle, tableau posé dans une carte blanche aux coins arrondis, sans quadrillage, en-têtes gris sans relief (22dff82) ; la grosse barre pleine qui portait le pourcentage devient une barre fine et arrondie (`JaugeBudget`), le pourcentage écrit à sa droite, orange près de la limite, rouge et gras en dépassement ; lignes un peu plus hautes ; trois couleurs `moderne_jauge_*` dans `theme.py`, clair et sombre (99825ee). Défaut vu sur l'aperçu et corrigé dans le même commit : sur la ligne choisie, le « 130 % » rouge ne se lisait pas sur le bleu de la sélection ; il passe dans la couleur du texte sélectionné. Notice complétée. Tests écrits d'abord et vus en échec (`tests/test_budget_moderne.py`, 15 cas) ; deux anciens tests suivent le nouvel écran (tableau retrouvé dans sa carte, pourcentages lus sur les jauges). 1534 tests sur 1534 ; `ruff --select F` propre. Fenêtre entière à 1280 px : pas de défilement de côté, largeur minimale inchangée (1110 px). Exe d'essai reconstruit, recopié (base de l'essai identique avant et après, factures intactes), lancé : l'écran Budget s'affiche sur la copie des données de l'auteur, rien de coupé ; refermé normalement.
**Pourquoi.** Suite de l'essai moderne (Bilan le 10-12, Opérations le 11-12), en parallèle de la sortie du 01-01-2027, qui ne reçoit rien de cette branche.
**Fait aussi (signalé par l'auteur).** La case de recherche des Opérations n'avait pas la petite loupe montrée par la maquette : loupe dessinée dans le gris discret du thème, au début de la case (21a3d5a). Test écrit d'abord et vu en échec ; 1535 tests sur 1535 ; vue dans l'exe d'essai reconstruit.
**Reste.** Avis de l'auteur sur l'écran vu en vrai dans l'essai. Les anciennes couleurs `budget_*` de `theme.py` ne servent plus dans la branche (gardées pour ne pas s'écarter de `main`). Écrans encore à moderniser : Catégories, Prévisionnel. Recherche des mots interdits refaite à la main sur `git diff main` et les messages des deux commits : rien trouvé.

## 11-12-2026 — Exe d'essai de la version moderne, sur une copie des données de l'auteur

**Fait.** Branche `essai-design-moderne` : le titre de la fenêtre porte « (essai moderne) » (b2bf2a2), puisque l'exe d'essai garde le numéro 1.42.42 et tourne à côté du vrai. Exe construit sans le .bat dans le `dist` de la branche ; le code moderne retrouvé dans ses modules (`BoutonsSegmentes`, `DelegueCategorieReunie`, carte des Opérations, titre). Dossier d'essai `F:\Projets\Pecule\Pecule-essai-moderne-exe` : le programme, une copie de la base faite par l'API de sauvegarde de SQLite sur une connexion en lecture seule (mêmes opérations, même total ; vraie base identique à l'octet près avant et après), une copie des factures jointes ; raccourci « Pécule — essai moderne » sur le Bureau. Lancé : titre « Pécule — v1.42.42 (essai moderne) », barre d'état sur la copie, sauvegarde du jour dans le dossier d'essai, fermeture normale. Défaut vu sur les vraies données en grand écran et corrigé : la colonne réunie, plafonnée à 40 caractères, coupait des sous-catégories ; elle a désormais droit à ce qu'avaient les deux colonnes ensemble (bf8718c, test d'abord). 1515 tests sur 1515. Exe reconstruit et remis dans le dossier d'essai. Puis, signalé par l'auteur sur l'essai : les quatre tuiles du Bilan n'étaient pas alignées (la plus remplie donnait sa hauteur à la rangée, et dans les autres titres et montants descendaient). Contenu tassé en haut de chaque tuile, titres à une hauteur commune (10f11c7), hauteur qui redescend quand la fenêtre s'élargit (b9e75de) ; deux tests d'abord, 1517 tests sur 1517 ; vérifié dans l'exe d'essai, reconstruit. Enfin, les deux points ouverts des Opérations : les quatre filtres tiennent sur une ligne à 1280 px (bouton de période monté sur la ligne de la recherche, écarts resserrés, aucun libellé changé ; 5a56940), et les parts dépliées d'une opération ventilée passent du fond ivoire au gris pâle moderne (c293a49). Tests d'abord ; 1519 tests sur 1519 ; exe d'essai reconstruit.
**Pourquoi.** Demande de l'auteur : voir la version moderne avec ses données, sans toucher à son installation.
**Reste.** Ce qui se saisit dans l'essai reste dans la copie, jamais dans la vraie base. Le thème et la taille du texte sont des préférences de Windows communes aux deux exe : les changer dans l'essai les change aussi dans le vrai. Le contrôle avant livraison ne lit que `Comptes-Budget` : pour la branche, seule sa recherche de mots interdits a été refaite à la main (79 mots, aucun trouvé dans le code ni les commits).

## 11-12-2026 — Essai d'un design moderne sur l'écran Opérations (branche à part)

**Fait.** Branche `essai-design-moderne` : `main` (1.42.42) fusionnée dedans sans conflit (7e29dea), suite complète passée (1502 sur 1502). Puis l'écran Opérations, d'après une maquette avant / après acceptée par l'auteur, en quatre commits locaux : catégorie et sous-catégorie dans une seule colonne, « Logement › Internet », la sous-catégorie en gris et sa colonne masquée (c2fa190) ; tableau et totaux dans une carte blanche sur fond gris pâle, sans quadrillage (5a82744) ; recherche sur toute la largeur, sur sa ligne à elle (06d284a) ; Sens et Pointage en boutons côte à côte, un clic suffit (7a0d22a, nouveau module `ui/segments.py`, qui se lit comme une liste déroulante). Défaut vu sur l'aperçu et corrigé : la sous-catégorie d'une opération ventilée s'écrivait en gras (8f167dc). Un test écrit d'abord et vu en échec pour chaque étape ; 1513 tests sur 1513 ; `ruff --select F` propre. Notice : la sous-catégorie d'une opération ventilée, à sa nouvelle place.
**Pourquoi.** Suite de l'essai moderne commencé sur le Bilan le 10-12, en parallèle de la sortie du 01-01-2027, qui ne reçoit rien de cette branche.
**Reste.** Mesuré avec les vraies polices, la fenêtre réduite à sa largeur minimale : le Libellé passe de 36 à 115 px. Le test de cette largeur mesurait un reste de calcul de Qt (tableau qui déborde avec les polices des tests) ; il suit désormais le rapport de ces polices. Le test qui imposait 260 px à la recherche suit la nouvelle règle. Fenêtre entière à 1280 px : pas de défilement de côté, largeur minimale inchangée (1110 px). Points ouverts : la ligne « Pointage » passe sous les autres filtres même à 1280 px ; les parts dépliées d'une opération ventilée gardent leur fond beige d'avant ; une sous-catégorie longue d'opération ventilée est coupée (texte entier au survol). Pas essayé à la main dans la vraie fenêtre, seulement en aperçus hors écran (`F:\Projets\livrables\design-moderne\operations\`).

## 11-12-2026 — 1.42.42 installée chez l'auteur

**Fait.** Version 1.42.42 (commit 5e83b6a) : contient la correspondance « Anthropic » / « Anthropique » du rapprochement et la notice relue le 09-12. Contrôle avant livraison : 1498 tests sur 1498, confidentialité en ordre, numéro neuf ; deux points « À VOIR » acceptés (entrée de journal, écrite ici ; rappel « Échéances du mois » ouvert par le pilote sur ses données d'essai, comportement normal). Exe construit sans le .bat ; correction trouvée dans le module `pieces` de l'exe. Déployé à la main : ancien exe gardé en `Pecule.exe.avant-1.42.42`, `_internal` recopié, base identique à l'octet près avant et après. Lancé sur une copie de la base : titre « Pécule — v1.42.42 — Compte courant », fermeture normale.
**Pourquoi.** Demande de l'auteur, après la correction du rapprochement.
**Reste.** Bouton « Rapprocher des factures » pas essayé à l'écran (tests seulement). Ancien exe `avant-1.42.41` (1.42.40) mis à la Corbeille avec l'accord de l'auteur : reste `avant-1.42.42` comme filet.

## 11-12-2026 — Rapprochement des factures : « Anthropic » retrouve « Anthropique »

**Fait.** Dans `pieces.py`, l'équivalence `"anthropic": ("anthropique",)` rejoint celle d'Amazon (`amzn`). Test `test_anthropic_reconnu_sous_le_libelle_francise_anthropique` écrit d'abord et vu en échec. Suite complète : 1498 tests sur 1498.
**Pourquoi.** Le filtre du magasin demande que chaque mot du nom du fichier commence un mot du libellé ; « anthropic » ne commence pas « anthropique » (c ≠ q). Des factures `Anthropic_…` de l'auteur ne trouvaient donc pas leurs opérations, libellées « Anthropique » ; il a fallu les joindre à la main.
**Reste.** Pas d'exe construit : la correction entrera dans la sortie du 01-01-2027. D'autres enseignes peuvent avoir le même genre d'écart de nom ; on les ajoutera à mesure qu'elles apparaissent.

## 10-12-2026 — Essai d'un design moderne sur l'écran Bilan (branche à part)

**Fait.** Maquette HTML d'un style plus moderne (fond gris très pâle, cartes blanches, une couleur d'accent, titres en minuscules), puis essai sur le seul écran Bilan, dans la branche `essai-design-moderne` (commit 05f1d42, rien sur `main`). Cartes et tuiles blanches à trait fin ; titres posés sur la carte, sans la bande bleue dégradée ; tuiles sans liseré coloré, montant plus grand ; bandeau de la carte bancaire en carte blanche ; bandeaux et alertes plus arrondis ; plus d'espace entre les blocs. Couleurs dans `theme.py` (clés « moderne_… », clair et sombre). Quatre tests adaptés au nouveau style. Suite complète : 1497 tests sur 1497 ; aperçus avant/après rendus avec des données inventées, en clair et en sombre.
**Pourquoi.** L'auteur a demandé un design plus moderne, sans partir de la charte actuelle, essayé d'abord sur un seul écran.
**Fait aussi (étape 2, à la demande de l'auteur).** Commit 9cf42d7, après 05f1d42 : « Répartition des dépenses » en barres horizontales à la place du camembert (huit lignes au plus, le reste dans « Autres », clic droit vers les mouvements), impression du Bilan adaptée ; « Ce mois-ci » et « Encours carte bancaire » réunis dans une seule carte, le verdict gardant sa couleur par un trait à gauche. Cinq tests du camembert adaptés ; un test a trouvé le message de période vide sans son nom commun `etatVide`, corrigé. Suite complète : 1497 tests sur 1497. En moitié d'écran, le contenu du Bilan demande 749 px au lieu de 688.
**Fait aussi (étape 3, décision de l'auteur).** Liste « Dépenses par catégorie » retirée du Bilan : elle répétait la répartition en barres (mêmes catégories, montants, parts et clic droit). Notice et impression suivent ; tests du clic droit reportés sur la répartition, en montrant le Bilan hors écran (sans cela, Qt ne place pas les étiquettes des barres). 1497 tests sur 1497 ; en moitié d'écran, contenu du Bilan à 707 px.
**Fait aussi (étape 4).** Bilan de l'essai photographié sur une copie de la vraie base (copie par la sauvegarde de SQLite, original ouvert en lecture seule, empreinte inchangée). Tout s'affiche ; défaut trouvé : la barre « Autres », grise, se confondait avec une catégorie grise. Corrigé : barre creuse, nombre de catégories réunies dans son nom, détail au survol ; test écrit d'abord et vu en échec. 1501 tests sur 1501. Décision de l'auteur : la sortie de début janvier n'est pas touchée, la version moderne avance en parallèle dans sa branche.
**Reste.** Avis de l'auteur. Lancé depuis le dossier de l'essai, `py pecule.py` n'ouvre pas les vraies données (il prend la base de `%LOCALAPPDATA%\Pecule`) : pour un usage réel, il faudra un exe d'essai. La carte « Sources de revenus » reste presque vide à côté des « Plus grosses dépenses » (déjà le cas avant). Non faits : écrans dans le bandeau de gauche, icônes au trait (nouveaux fichiers à accepter), ombres des cartes. Le reste de l'appli garde le fond crème : l'écart se voit autour du Bilan. Rien à reporter sur `main` avant la sortie de janvier (code gelé le 24-12).

## 10-12-2026 — README allégé, partie développeurs dans DEVELOPPEMENT.md

**Fait.** Commit local eafc9be, rien de poussé. En tête du README : une phrase d'accroche (« Hors ligne, sans compte, sans abonnement »), une section « Vos données restent chez vous » (aucune connexion à Internet, aucun compte, tout sur le disque, code public, lien vers la page de confidentialité), et « Version publiée » réduit au numéro et à un lien vers les notes de version (le contrôle avant livraison lit toujours ce numéro). Les petits détails de fin d'« Au quotidien » sont regroupés en une ligne « Et aussi ». Nouvelle section « Comment Pécule est fait », reprise en anglais : le code est écrit par Claude Code sous la direction de l'auteur, qui essaie chaque version sur de vrais comptes avant de la publier. La partie développeurs (lancement depuis le code, construction de l'exe, architecture, données et fichiers, notes de développement) passe telle quelle dans `DEVELOPPEMENT.md` : le README passe de 630 à 362 lignes. Tests liés au README : 23 sur 23 ; contrôle avant livraison : 1497 tests sur 1497, confidentialité en ordre.
**Pourquoi.** Comparaison avec le README d'un logiciel homonyme : la partie française ne disait nulle part que Pécule est hors ligne, ce qui le distingue le plus ; la moitié du fichier s'adressait aux développeurs. Mention de Claude Code ajoutée par transparence (décision de l'auteur).
**Reste.** Le contrôle avant livraison a tourné avant le commit (README alors non commité) ; à relancer avant la sortie. Site fait le même jour (commit local 025882c, demande de l'auteur) : accroche « Hors ligne, sans compte, sans abonnement » en tête de la page d'accueil et section « Comment Pécule est fait » après « Confidentialité » ; page vue dans un navigateur, tests du site 21 sur 21. L'arborescence du code, déplacée telle quelle, reste incomplète.

## 09-12-2026 — Notice, Lisez-moi et README relus avant la sortie de janvier

**Fait.** Relecture des trois textes face au code de tout ce qui a changé depuis la 1.42.29 (rapport hors du dépôt). 30 points relevés, 24 corrigés, 6 écartés après vérification (une faute qui n'en était pas une, deux numéros de version voulus, quatre détails sans effet pour l'utilisateur). **Notice** : noms exacts du bouton « 🏷️ Recatégoriser toutes ces opérations… », des entrées « 📄 Ouvrir « … » » et « ✖ Retirer « … »… » d'une facture et de la tuile « 💼 Solde bancaire réel (pointé) » ; date de fin et fréquence « toutes les deux semaines » des récurrences ; frais du débit différé importés ; montants « 1,250 » signalés aussi en QIF ; une opération ventilée d'un fichier QIF se ventile ensuite dans Pécule ; dossier Documents proposé à l'export et au PDF. **Lisez-moi** : la liste « Nouveautés » part désormais de la 1.42.29 (elle partait de la 1.41.28 et répétait ce qui est déjà publié) ; débit différé et QIF complétés. **README** : ventilation, factures jointes, période au choix et clic droit du Bilan ; contenu de l'export ; la phrase anglaise sur Linux et macOS retirée (pas de version Linux pour l'instant, macOS jamais essayé ; décision de l'auteur), le README dit seulement « Runs on Windows 10/11 » ; lien vers le compte Instagram des applis. Suite complète : 1497 passés sur 1497. Contrôle avant livraison avec `--notice-relue` : notice à jour, confidentialité en ordre.
**Pourquoi.** Préparation de la sortie du 01-01-2027, avant le gel du 24-12.
**Reste.** L'exe installé (1.42.41) n'a pas ces textes : construire un nouvel exe avant la sortie. Le paragraphe « Version publiée » du README et la page du site se mettent à jour le jour de la sortie. L'arborescence du code dans le README n'est pas complète (fichiers récents absents). Le site, les captures et la vidéo n'ont pas été relus. Lien Instagram non ouvert pour vérification.

## 09-12-2026 — 1.42.41 installée chez l'auteur : Documents proposé à l'export et au PDF

**Fait.** À la demande de l'auteur. Numéro 1.42.41 (commit local 8076d25). Contrôle avant livraison : aucun blocage, 1497 tests sur 1497, confidentialité et numéro en ordre ; trois « À VOIR » acceptés (cette entrée, écrite ensuite ; la notice, qui ne décrit pas ce dossier ; l'invite « Échéances du mois » du pilote, déjà connue). Exe construit sans le .bat ; `DocumentsLocation` retrouvé dans les modules `main_window` et `impression` de l'exe. Déploiement : Pécule était fermé ; copie `comptes-avant-1.42.41-2026-12-09.db` dans `sauvegardes\` (même empreinte que la base), ancien exe gardé sous `Pecule.exe.avant-1.42.41`, `_internal` recopié (robocopy code 1). Base identique avant et après la copie (SHA-256). Vu dans la vraie fenêtre, Pécule lancé par l'Explorateur comme lors de l'essai du matin : « Exporter vers une autre installation » s'ouvre sur Documents (le matin : `C:\Windows\System32`) ; annulé, aucun fichier écrit. Titre « Pécule — v1.42.41 — Compte courant ». Laissé ouvert.
**Pourquoi.** Demande de l'auteur, le jour même de la correction.
**Reste.** Avec l'accord de l'auteur, `Pecule.exe.avant-1.42.40` est parti à la Corbeille le même jour ; seul `Pecule.exe.avant-1.42.41` reste comme filet. « Enregistrer en PDF… » n'a été vu que par les tests.

## 09-12-2026 — Export et PDF : le dossier Documents est proposé

**Fait.** À la demande de l'auteur, après l'essai à la main ci-dessous. « Exporter vers une autre installation » propose maintenant `Documents\comptes_export.json`, et « 💾 Enregistrer en PDF… » propose `Documents\<nom>.pdf` dans toutes les fenêtres d'aperçu (opérations, Bilan, rapport du mois, Recherche : classe commune `FenetreApercu`). Même façon de faire que l'export CSV de l'onglet Opérations, qui le faisait déjà. Tests écrits d'abord (`tests/test_dossier_propose_enregistrer.py`, 4 cas) : 3 en échec avant (nom sans dossier), le quatrième (export CSV) sert de témoin ; réussite après. Suite complète : 1497 passés sur 1497. Notice et Lisez-moi ne décrivent pas ce dossier : inchangés. Pas de nouvel exe.
**Pourquoi.** Un nom sans dossier laissait Windows ouvrir le dossier de lancement de Pécule : celui du programme par les raccourcis, `C:\Windows\System32` lancé autrement. Les fenêtres d'ouverture (import d'un relevé, fusion) ne sont pas touchées : Windows y retient le dernier dossier choisi, plus utile qu'un dossier imposé.
**Reste.** Pas vu dans la vraie fenêtre de Windows (les tests remplacent la fenêtre « Enregistrer sous ») : à regarder avec le prochain exe.

## 09-12-2026 — Essais à la main de la 1.42.40 (période au choix, factures jointes)

**Fait.** Sortie publique fixée par l'auteur au 01-01-2027, code gelé le 24-12-2026. Essais avec de vrais clics sur l'exe 1.42.40, recopié avec une copie de la base de l'auteur et de ses factures dans un dossier d'essai (la vraie base, contrôlée par SHA-256, est identique avant et après). **Période au choix** : les raccourcis « Trimestre précédent » (du 01/07 au 30/09) et « 30 derniers jours » (du 10/11 au 09/12) remplissent les bonnes dates ; la liste, le compteur et les totaux suivent ; la barre du haut change de mois sans toucher l'onglet Opérations tant que la période au choix est active ; « Revenir à la barre du haut » rend la main ; l'aperçu d'impression reprend la période et le même nombre d'opérations. **📎 dans la Recherche globale** : présent devant les opérations qui ont une facture, absent sur les autres. **Rapprocher des factures** : sur 25 factures déjà jointes, toutes reconnues « déjà jointe », paiement en 4 fois compris ; avec deux factures fictives, celle qui a le montant et le jour d'un prélèvement d'un autre organisme n'est pas proposée (« aucune opération trouvée »), celle du bon magasin est proposée, cochée et jointe (📎 visible). **Retrait** : la confirmation (bouton par défaut « Garder ») annonce la réserve de 13 mois ; la copie part dans `pieces\retirees\`, le fichier d'origine n'est pas touché. **Export puis fusion** vers un second poste d'essai à base vide : 197 factures sur 197 arrivées, contenus identiques (empreintes comparées) ; une seconde fusion du même fichier ne reprend rien.
**Pourquoi.** Ces fonctions n'avaient été vérifiées que par les tests et par des fenêtres ouvertes hors écran ; il fallait les voir marcher comme l'utilisateur s'en sert, avant le gel.
**Reste.** Petit constat, non corrigé : « Exporter vers une autre installation » propose `comptes_export.json` sans dossier, donc dans le dossier de lancement du programme. Par les raccourcis (Bureau, menu Démarrer de l'installeur), c'est le dossier du programme ; lancé autrement, ce peut être `C:\Windows\System32`. Proposer plutôt le dossier Documents : à décider par l'auteur.

## 08-12-2026 — 1.42.40 installée chez l'auteur : factures jointes

**Fait.** À la demande de l'auteur, une seule version pour les trois changements du jour (entrées ci-dessous) : réserve de 13 mois des copies retirées avec export et fusion des factures, 📎 dans la Recherche globale, nom du magasin dans le rapprochement. Numéro 1.42.40 (commit local b7f2419). Contrôle avant livraison : aucun blocage, 1493 tests sur 1493, confidentialité et numéro en ordre ; deux « À VOIR » acceptés (cette entrée, écrite ensuite ; l'invite « Échéances du mois » du pilote, déjà connue). Exe construit sans le .bat ; `remettre_pieces_de_la_reserve`, `_pieces_exportees`, `tx_ids_avec_pieces` (Recherche) et `lire_magasin` retrouvés dans les modules de l'exe. Déploiement : Pécule était fermé ; copie `comptes-avant-1.42.40-2026-12-08.db` dans `sauvegardes\` (même empreinte que la base), ancien exe gardé sous `Pecule.exe.avant-1.42.40`, `_internal` recopié (robocopy code 1). Base identique avant et après (SHA-256). Relancé : titre « Pécule — v1.42.40 — Compte courant », dossier des factures intact, aucune réserve créée (pas de facture orpheline). Laissé ouvert.
**Pourquoi.** Demande de l'auteur, le jour même des changements.
**Reste.** Essai avec de vrais clics : export puis fusion, retrait d'une facture, 📎 dans la Recherche, « Rapprocher des factures ». Avec l'accord de l'auteur, `Pecule.exe.avant-1.42.39` est parti à la Corbeille le même jour ; seul `Pecule.exe.avant-1.42.40` reste comme filet.

## 08-12-2026 — Rapprocher des factures : le nom du magasin filtre les propositions

**Fait.** Le début du nom d'un fichier de facture, avant la date, désigne le magasin (« Leclerc_2026-11-03_45,20EUR.pdf ») : « 📎 Rapprocher des factures » ne propose plus que les opérations dont le libellé, affiché ou de la banque, contient ce nom. Cela vaut pour le montant exact, l'achat groupé (le débit doit porter le magasin de chaque facture) et le paiement en plusieurs fois. Accents et majuscules sont ignorés ; les mots génériques (« Facture », « Ticket », « Reçu »…), les nombres et les mots de moins de trois lettres sont écartés ; « AMZN » est reconnu pour Amazon (`EQUIVALENCES`, `pieces.py`). Sans magasin lisible, le rapprochement reste celui d'avant. Notice complétée ; elle ne dit plus que les copies d'une opération supprimée sont effacées au lancement suivant (réserve de 13 mois). Tests écrits d'abord (`tests/test_rapprochement_magasin.py`, 10 cas : 6 en échec avant, les 4 autres gardent les cas qui doivent continuer de marcher) ; les opérations d'essai des anciens tests du rapprochement reçoivent le libellé de leur magasin (elles n'en avaient aucun). Suite complète : 1493 passés sur 1493. Essai sur les vrais dossiers de tickets de l'auteur et une copie de sa base, ancien et nouveau calcul côte à côte : les propositions d'autres organismes (frais bancaires, abonnements) disparaissent, aucune facture déjà jointe n'est perdue, la seule proposition restante est une opération du bon magasin. Commit local 68aaaa4, pas de nouvel exe.
**Pourquoi.** L'auteur a vu proposer des prélèvements d'autres organismes, de même montant, pour ses tickets de supermarché. Choix de l'auteur du jour : un filtre (option A) plutôt qu'un simple ordre, qui aurait laissé ces propositions.
**Reste.** Une banque qui écrit la raison sociale du magasin au lieu de son enseigne empêche la proposition : la facture se joint alors à la main. Seule l'abréviation d'Amazon est connue ; les libellés des banques des autres utilisateurs ne sont pas connus.

## 08-12-2026 — Recherche globale : 📎 devant les opérations qui ont une facture

**Fait.** La Recherche globale (🔎, Ctrl+F) montre le 📎 devant le libellé d'une opération qui a une facture jointe, comme l'onglet Opérations ; la marque suit une modification faite depuis la Recherche. La notice le dit, et son paragraphe « Dans la liste » ne dit plus que retirer une facture efface aussitôt sa copie (réserve de 13 mois, entrée ci-dessous). Deux tests d'abord (`test_pieces_jointes_ecran.py`) : échec avant (pas de 📎), réussite après ; suite complète : 1483 passés sur 1483. Vu dans la vraie fenêtre de Recherche, ouverte sans affichage sur une copie de la base de l'auteur : les opérations jointes portent le 📎, les autres non, et la recherche par libellé les trouve toujours. Commit local 1072bfe, pas de nouvel exe.
**Pourquoi.** Reste des pièces jointes avant la sortie de janvier.
**Reste.** Le clic droit Ouvrir / Retirer une facture n'existe que dans l'onglet Opérations (pas demandé dans la Recherche). L'aperçu d'impression de la Recherche, comme celui des Opérations, n'imprime pas le 📎.

## 08-12-2026 — Factures jointes : réserve des copies retirées, export et fusion

**Fait.** Deux trous fermés pour les factures jointes. **Sauvegarde du jour** : une facture retirée, ou dont l'opération est supprimée, n'est plus effacée ; sa copie part dans `pieces\retirees\` et y reste environ 13 mois (400 jours, `JOURS_RESERVE_PIECES`), comptés depuis le retrait. À l'ouverture, Pécule remet en place les copies qu'une base cite mais qui sont dans la réserve (cas d'une sauvegarde recopiée à la place de la base), puis retire les factures orphelines, puis vide la réserve de ce qui a dépassé le délai. **Export vers une autre installation** : les factures voyagent dans le même fichier `.json` (partie `pieces_jointes`, contenu en base64, empreinte SHA-256) ; la fusion les ajoute sans retirer ni remplacer celles du poste, refait le nom local de chaque copie, refuse tout le fichier si une seule facture est abîmée, et retire les copies déjà écrites si la fusion échoue. Un export d'avant reste accepté, et les versions d'avant lisent le nouveau en ignorant cette partie. Notice (§ 8), `Lisez-moi.txt`, infobulle de l'export, message de fin de fusion et confirmation « Retirer la facture » mis à jour. Tests écrits d'abord (`tests/test_pieces_reserve_export.py`, 21 cas : 19 en échec sur l'ancien code, les 2 autres gardent des cas déjà justes) ; suite complète : 1481 passés sur 1481. Essai sur une copie de la base de l'auteur et de ses factures : toutes exportées, toutes rendues à l'identique dans une base neuve (empreintes comparées), seconde fusion sans doublon ; la fenêtre principale ouverte sur cette copie a remis en place une facture placée exprès dans la réserve. Commit local 80dc6e6, rien poussé, pas de nouvel exe.
**Pourquoi.** Choix de l'auteur du jour (deux options présentées pour chaque point) : une réserve plutôt qu'une copie quotidienne du dossier des factures, qui aurait pesé plus d'un gigaoctet avec la rotation des sauvegardes ; les factures dans le `.json` plutôt qu'une archive `.zip`, que les versions actuelles n'auraient pas su relire.
**Reste.** Le fichier d'export pèse environ un tiers de plus que le dossier des factures (encodage base64). Limite dite dans la notice : une facture retirée sur un poste revient si l'on fusionne un export de l'autre poste qui l'a encore. Pas d'essai avec de vrais clics (fenêtre d'export, de fusion, retrait d'une facture) ; la confirmation « Retirer la facture » n'est vérifiée que par la relecture. Restent aussi le 📎 dans la Recherche et le nom du magasin dans le rapprochement.

## 08-12-2026 — Relevés LCL : correctif confirmé par l'utilisateur

**Fait.** L'utilisateur de LCL qui ne pouvait pas importer son relevé CSV (entrée du 18-11-2026) a confirmé par téléphone à l'auteur que ses relevés s'importent normalement avec la version publique 1.42.29. Aucun changement de code.
**Pourquoi.** Le correctif des lignes de solde courtes (1.42.19) n'avait été essayé que chez l'auteur, sur le fichier de cet utilisateur ; c'est la première confirmation chez l'utilisateur lui-même, avec la version publiée.
**Page d'aide complétée le même jour.** `docs/import-csv-problemes.html` (« Mon relevé ne s'importe pas ») a maintenant un cas « Relevé LCL : le fichier « T_cpte_… » est refusé ». Il dit que ce relevé est reconnu sans ligne de titres depuis la 1.41.28, et ses lignes de solde courtes depuis la 1.42.29 ; la solution est de mettre Pécule à jour et d'importer le fichier tel que téléchargé, sans y ajouter de titres. Le premier cas (« Aucune ligne ne nomme les colonnes… ») signale cette exception. La description de la page et la date du plan du site (`sitemap.xml`) suivent. Texte confronté au code (`csv_import.py`, relevé sans titres) et au message réel ; page relue dans le navigateur. Les seuls mots de la liste interdite trouvés sont dans le pseudo GitHub, déjà présent dans les liens.
**Reste.** La page partira en ligne avec la sortie de janvier (rien poussé).

## 07-12-2026 — Fenêtre du clic droit du Bilan : retrouver une ligne dans les Opérations

**Fait.** Dans les fenêtres ouvertes par le clic droit du Bilan (« Dépenses par catégorie », « Sources de revenus », lignes regroupées de « Plus grosses dépenses »), le libellé précise entre parenthèses ce qui permet de retrouver la ligne dans l'onglet Opérations : le montant du ticket entier quand la ligne n'est qu'une part d'une opération ventilée (« part de … »), et la date d'achat quand la colonne Date montre un autre jour (sélecteur « Date » sur valeur, achat à la carte à débit différé : « achat du … »). Une petite note sous le total explique alors la colonne Date. Montants et totaux inchangés. Notice intégrée complétée. Trois tests écrits d'abord (`test_mouvements_categorie.py`), en échec avant, verts après ; suite complète : 1460 passés sur 1460. Vu dans la vraie fenêtre, ouverte sur une copie de la base de l'auteur : les deux lignes concernées portent leurs précisions, le total ne bouge pas, rien n'est coupé.
**Pourquoi.** L'auteur voyait dans cette fenêtre une petite ligne Lidl datée du jour du prélèvement et ne la trouvait pas dans les Opérations : c'était la part d'un gros ticket acheté deux semaines plus tôt. Les données et le calcul étaient justes ; c'est l'affichage qui égarait.
**Version.** 1.42.39, installée chez l'auteur le 07-12-2026. Contrôle avant livraison : 1460 tests sur 1460, confidentialité et numéro en ordre ; seul point « à voir » accepté : la fenêtre « Échéances du mois » de la base de démonstration au démarrage du pilote. Modification retrouvée dans l'exe (module du Bilan extrait) ; base de l'auteur identique avant et après (empreinte SHA-256) ; exe lancé sur une copie de la base : titre « v1.42.39 », fermeture propre. Ancien exe gardé en `Pecule.exe.avant-1.42.39`.
**Reste.** Partira avec la sortie de janvier.

## 04-12-2026 — Bouton « Soldes des comptes » (ex « Tous les comptes »)

**Fait.** Le bouton à droite de la liste « Compte » s'appelle désormais « 📊 Soldes des comptes », et la fenêtre qu'il ouvre porte le même titre (avant : « Tous mes comptes »). Son infobulle précise que l'écran reste sur le compte choisi. Notice intégrée, Lisez-moi et README suivent ; la notice ajoute que le reste de l'écran montre toujours un seul compte à la fois. Tests modifiés d'abord (`test_relecture_comportements.py` pour le nom du bouton, `test_recapitulatif.py` pour le titre de la fenêtre) : 2 échecs avant, réussite après. Suite complète : 1456 passés sur 1456. Parti dans la 1.42.38, construite juste après pour un autre sujet ; vérifié dans l'exe installé (le nouveau nom est dans les modules `main_window` et `recapitulatif`, l'ancien n'y est plus) puis dans la vraie fenêtre : le bouton s'affiche sous son nouveau nom et ouvre la fenêtre « Soldes des comptes ».
**Pourquoi.** Un utilisateur s'attendait à ce que « Tous les comptes » fasse passer tout l'écran à l'ensemble de ses comptes ; le bouton n'ouvre que les soldes. Choix de l'auteur : corriger le nom tout de suite plutôt que d'attendre une vue réunie.
**Reste.** Une vraie vue de tous les comptes réunis (et le classement des comptes par genre) n'existe pas : gros chantier, à décider par l'auteur. Le changement partira avec la prochaine sortie publique.

## 04-12-2026 — 1.42.38 : sans sous-catégorie sur la première part, celle de l'opération

**Fait.** Demande de l'auteur : sur ses tickets de supermarché ventilés dont la première part n'a pas de sous-catégorie, la ligne mère restait vide. Elle montre désormais la sous-catégorie de l'opération elle-même, avec une bulle qui le dit ; vide seulement si ni la part ni l'opération n'en ont. Le test de la 1.42.37 qui exigeait une case vide est remplacé (la règle a changé, à la demande de l'auteur) ; nouveau test d'abord : 1 échec avant, réussite après. Notice complétée. Suite complète : 1457 passés sur 1457. Numéro 1.42.38.
**Pourquoi.** Pour l'auteur, la ligne mère décrit l'achat (un supermarché), les parts décrivent son contenu. La sous-catégorie de la première part reste prioritaire (décision du jour même) ; celle de l'opération n'est qu'un repli.
**Installé chez l'auteur** (exe construit, correctif retrouvé dans l'exe, base identique avant et après, bulle vérifiée à l'écran). Dans sa base seulement, et à sa demande : les opérations ventilées de supermarché sans aucune sous-catégorie reçoivent « Hyper/supermarche » (essai sur une copie, sauvegarde avant ; total et parts inchangés, intégrité ok).
Ancien exe `avant-1.42.37` à la Corbeille (accord de l'auteur) ; seul `avant-1.42.38` reste.
**Reste.** Sortie publique avec la version de début janvier.

## 04-12-2026 — 1.42.37 : sous-catégorie de la première part sur la ligne mère

**Fait.** Demande de l'auteur : la colonne Sous-catégorie d'une opération ventilée était vide. Elle montre maintenant celle de la première part (la part qui prend le reste du montant), avec une bulle qui le dit ; la colonne Catégorie garde « ✂ N catégories ». Une première part sans sous-catégorie laisse la case vide. Notice complétée (« Dans la liste »). Tests écrits d'abord dans `tests/test_ventilation.py` : 1 échec avant (case vide), réussite après ; un second garde qu'on ne revient pas à la sous-catégorie d'avant la ventilation. Suite complète : 1456 passés sur 1456. Numéro 1.42.37.
**Pourquoi.** Choix de l'auteur entre deux options (04-12-2026) : la première part, toujours à jour avec les parts, plutôt que la sous-catégorie gardée d'avant la ventilation, que Pécule ne met pas à jour quand les parts changent.
**Installée chez l'auteur le même jour.** Contrôle avant livraison : un seul « À VOIR » accepté (invite « Échéances du mois » du pilote) ; 1456 tests sur 1456. Exe construit sans le .bat ; le texte de la nouvelle bulle retrouvé dans le module `models` de l'exe. Pécule était fermé ; copie `comptes-avant-1.42.37-2026-12-04.db`, ancien exe gardé sous `Pecule.exe.avant-1.42.37`, `_internal` recopié (robocopy code 1), base identique avant et après (SHA-256). Vu dans la vraie fenêtre : la ligne d'une opération ventilée montre la sous-catégorie de sa première part, bulle comprise. Laissé ouvert.
**Reste.** Avec l'accord de l'auteur, `Pecule.exe.avant-1.42.36` est parti à la Corbeille le même jour ; seul `Pecule.exe.avant-1.42.37` reste comme filet.

## 04-12-2026 — 1.42.36 : double-clic sur une part, la ventilation s'ouvre

**Fait.** Demande de l'auteur : il voulait compléter la sous-catégorie d'une part en cliquant sur sa ligne « ↳ part » dans Opérations. Le double-clic ouvrait la fiche de l'opération entière, qui n'a qu'une sous-catégorie. Désormais, un double-clic sur une part ouvre la fenêtre « Ventiler l'opération », le curseur dans la sous-catégorie de cette part (`OperationsView._rang_de_la_part`, paramètre `rang` de `ventiler_selection`). La ligne mère ouvre toujours sa fiche. Infobulle des parts et notice (liste des gestes, paragraphe « Modifier ou annuler ») mises à jour. Tests écrits d'abord dans `tests/test_ventilation.py` : 2 échecs avant (la fiche s'ouvrait), réussite après ; un troisième garde le double-clic sur la ligne mère. Suite complète : 1454 passés sur 1454. Numéro 1.42.36.
**Pourquoi.** Le tableau ne se modifie jamais en place (règle commune des applis : on modifie par une fenêtre) ; écrire dans les cases du tableau a été écarté, une seule exception dans les trois applis et le risque de changer une ligne sans le vouloir.
**Reste.** Rien sur le code.

**Installée chez l'auteur le même jour.** Contrôle avant livraison : un seul « À VOIR » accepté (invite « Échéances du mois » du pilote, déjà connue) ; 1454 tests sur 1454. Exe construit sans le .bat ; `_rang_de_la_part` et `rang` retrouvés dans le module `operations` de l'exe. Pécule était fermé ; copie `comptes-avant-1.42.36-2026-12-04.db` dans `sauvegardes\`, ancien exe gardé sous `Pecule.exe.avant-1.42.36`, `_internal` recopié (robocopy code 1), base identique avant et après (SHA-256). Essai dans la vraie fenêtre : double-clic sur une part d'une opération ventilée → « Ventiler l'opération » s'ouvre, curseur dans la sous-catégorie de cette part ; Annuler ferme sans question, parts inchangées. Laissé ouvert. Avec l'accord de l'auteur, `Pecule.exe.avant-1.42.35` est parti à la Corbeille le même jour ; seul `Pecule.exe.avant-1.42.36` reste comme filet.

## 04-12-2026 — 1.42.35 installée chez l'auteur : calendrier de la date de fin

**Fait.** À la demande de l'auteur. Numéro 1.42.35 (commit local 8207645). Contrôle avant livraison : aucun blocage ; trois « À VOIR » acceptés (entrée de journal écrite ensuite, notice qui ne décrit pas cette case, invite « Échéances du mois » du pilote déjà connue) ; 1451 tests passés sur 1451. Exe construit sans le .bat ; `case_date_de_fin`, `_CalendrierSurAujourdhui` et `SANS_DATE_DE_FIN` retrouvés dans le module `dialogs` de l'exe. Déploiement : Pécule était fermé ; copie `comptes-avant-1.42.35-2026-12-04.db` dans `sauvegardes\` (même empreinte que la base), ancien exe gardé sous `Pecule.exe.avant-1.42.35`, `_internal` recopié (robocopy code 1). Base identique avant et après (SHA-256). Relancé : titre « Pécule — v1.42.35 — Compte courant ». Essai dans la vraie fenêtre : Prévisionnel › Nouvelle opération récurrente › flèche de « Date de fin » : le calendrier s'ouvre sur décembre 2026, la case reste « (aucune) » ; Annuler ferme sans question ; base toujours identique. Laissé ouvert.
**Pourquoi.** Demande de l'auteur, le jour même de la correction.
**Reste.** Avec l'accord de l'auteur, `Pecule.exe.avant-1.42.34` est parti à la Corbeille le même jour ; seul `Pecule.exe.avant-1.42.35` reste comme filet. Fenêtre de saisie d'une opération (case « Opération récurrente ») pas essayée à la main, seulement par les tests.

## 04-12-2026 — Date de fin d'une récurrence : le calendrier s'ouvre sur le mois en cours

**Fait.** Défaut signalé par un utilisateur (version 1.42.29). « Aucune date de fin » est gardé dans la case comme le 01/01/1900, affiché « (aucune) » : le calendrier s'ouvrait donc en janvier 1900. Tant que la case est vide, il s'ouvre maintenant sur le mois en cours ; la case reste « (aucune) » tant qu'on ne clique pas un jour, et une date déjà choisie s'affiche toujours. Les deux cases concernées (saisie d'une opération avec « Opération récurrente » cochée, et fenêtre d'une récurrence) sont faites par une seule fonction, `case_date_de_fin` (`ui/dialogs.py`), et la constante `SANS_DATE_DE_FIN` remplace les quatre `QDate(1900, 1, 1)` écrits en dur. Tests écrits d'abord (`tests/test_date_de_fin_calendrier.py`, ouverture par un vrai clic sur la flèche de la case) : 2 échecs avant (1900 au lieu de décembre 2026), réussite après ; 2 autres gardent qu'ouvrir le calendrier sans rien choisir ne déclenche pas « Saisie non enregistrée », et qu'une date de fin existante reste affichée. Suite complète : 1451 passés sur 1451. Pas de nouvel exe.
**Pourquoi.** Il fallait remonter plus de cent vingt ans de calendrier pour choisir une date de fin. Le format des données ne change pas : « aucune » reste enregistré vide.
**Reste.** Vu ensuite dans la vraie fenêtre avec la 1.42.35 (entrée au-dessus). Taper la date au clavier dans une case « (aucune) » n'a pas été examiné.

## 04-12-2026 — 1.42.34 installée chez l'auteur : envois Wero sous le nom du destinataire

**Fait.** À la demande de l'auteur. Notice (§ import) et `Lisez-moi.txt` complétés d'une phrase sur les envois Wero ; numéro 1.42.34 (commit local 0e1cf68). Contrôle avant livraison : aucun blocage ; quatre « À VOIR » acceptés (code alors non commité, journal, notice relue, invite « Échéances du mois » du pilote déjà connue) ; 1447 tests passés sur 1447. Exe construit sans le .bat ; `sans_prefixe_wero` retrouvée dans les modules `csv_import` et `labels` de l'exe. Déploiement : Pécule fermé proprement (CloseMainWindow), copie `comptes-avant-1.42.34-2026-12-04.db` dans `sauvegardes\` (même empreinte que la base), ancien exe gardé sous `Pecule.exe.avant-1.42.34`, `_internal` recopié (robocopy code 1). Base identique avant et après (SHA-256). Relancé : titre « Pécule — v1.42.34 », laissé ouvert.
**Pourquoi.** Demande de l'auteur, le jour même du changement.
**Reste.** Pas encore d'import réel d'un envoi Wero avec cet exe : à regarder au prochain relevé. Avec l'accord de l'auteur, `Pecule.exe.avant-1.42.33` est parti à la Corbeille le même jour ; seul `Pecule.exe.avant-1.42.34` reste comme filet.

## 04-12-2026 — Envois Wero : seul le nom du destinataire s'affiche

**Fait.** À la demande de l'auteur. À l'import d'un relevé, un libellé qui commence par « ENVOI WERO » perd ce début : « ENVOI WERO JEAN EXEMPLE » s'affiche « JEAN EXEMPLE ». Le libellé entier de la banque reste dans le libellé d'origine (`libelle_op`), que lisent les règles, la recherche et la détection des doublons. Fonction `sans_prefixe_wero` (`labels.py`), appelée au seul endroit où l'import enregistre une opération (`csv_import.py`) ; un virement Wero reçu n'est pas touché, et un libellé n'est jamais vidé. Tests écrits d'abord (`tests/test_libelle_wero.py`, 9 cas : échec avant, réussite après), dont la règle sur le libellé de la banque qui classe encore et la réimportation sans doublon. Suite complète : 1447 passés sur 1447. Dans la base de l'auteur, à sa demande : une opération du jour renommée et classée à la main, et une règle « Famille › Virement emis » ajoutée pour ce destinataire. Pas de nouvel exe.
**Pourquoi.** L'auteur renommait chaque envoi Wero à la main ; « ENVOI WERO » n'apprend rien que la colonne Type ne dise déjà.
**Reste.** Effet seulement au prochain exe (pas encore construit) ; les opérations déjà en base ne changent pas (aucune ne commence plus par « ENVOI WERO » chez l'auteur). Notice à compléter d'une phrase avant la construction.

## 03-12-2026 — 1.42.33 installée chez l'auteur : raccourci « Trimestre précédent »

**Fait.** À la demande de l'auteur. Nouveau raccourci « Trimestre précédent » dans la fenêtre « 📅 Du … au … » de l'onglet Opérations : le trimestre civil entier avant celui en cours (le 03-12-2026 : du 01/07/2026 au 30/09/2026 ; en janvier : d'octobre à décembre de l'année d'avant). Test écrit d'abord (`test_trimestre_precedent`, cas de décembre, du 31/12, de janvier, du 1er avril et de fin juin : échec avant, réussite après). Avec un cinquième bouton sur une seule rangée, la fenêtre demandait 1388 px, plus que les 1280 de la charte : les raccourcis sont maintenant rangés par trois (964 px), gardé par `test_la_fenetre_tient_dans_1280_pixels` (échec avant, réussite après). Captures en clair et en sombre, hors du dépôt. Notice complétée. Suite complète : 1438 passés sur 1438. Numéro 1.42.33 (avec aussi le menu de gauche entier, les écrans vides d'un nouvel utilisateur et le bouton du Budget vide). Contrôle avant livraison : un seul blocage, le prénom de l'auteur dans un commentaire, retiré ; restaient l'entrée de ce journal et l'invite « Échéances du mois » du pilote, déjà connue. Exe construit ; le module du raccourci et le numéro retrouvés dans l'exe. Déploiement : Pécule était fermé ; copie `comptes-avant-1.42.33-2026-12-03.db` dans `sauvegardes\` (même empreinte que la base), ancien exe gardé sous `Pecule.exe.avant-1.42.33`, `_internal` recopié (robocopy code 1). Base identique avant et après (SHA-256). Premier lancement : titre « Pécule — v1.42.33 », fermeture normale, base toujours identique. Commits locaux 1f1a972, 33afc3a, f7e6c04, rien poussé.
**Pourquoi.** Demande de l'auteur, le jour même de la période au choix.
**Reste.** Avec l'accord de l'auteur, `Pecule.exe.avant-1.42.32` est parti à la Corbeille le même jour ; seul `Pecule.exe.avant-1.42.33` reste comme filet. Pas d'essai à la main avec de vrais clics dans la fenêtre de dates installée.

## 03-12-2026 — États vides : base sans opération → importer un relevé

**Fait.** Défaut relevé par l'analyse du 16-10-2026 : sur un compte sans aucune opération (nouvel utilisateur), le camembert du Bilan, le Budget, les Catégories et le message « rien à imprimer » de l'impression des opérations conseillaient de changer de période avec les flèches ‹ ›. Ils invitent désormais à importer le relevé téléchargé chez la banque (📥 Importer un relevé, à gauche), comme le faisait déjà l'onglet Opérations ; s'il existe des opérations hors de la période, le conseil de période reste. Phrase commune `TEXTE_AUCUNE_OPERATION` dans `ui/models.py`. Tests écrits d'abord (`tests/test_relecture_comportements.py`) : `test_base_vide_invite_a_importer_un_releve`, `test_impression_sur_base_vide_invite_a_importer`, et `test_periode_vide_conseille_de_changer_de_periode` refait sur une base qui a une opération ancienne ; 3 échecs avant, réussite après. Suite complète : 1435 passés sur 1435. Essai en vraie fenêtre sur deux bases neuves dans un dossier d'essai (une vide, une avec une seule opération fictive de 2020), en clair et en sombre : 16 captures (Bilan, Opérations, Budget, Catégories), gardées hors du dépôt. La notice ne décrit pas ces phrases : inchangée. Commit local c26b224, rien poussé, pas de nouvel exe.
**Pourquoi.** Un nouvel utilisateur ne trouvait aucune période à choisir : le seul geste utile est d'importer. La règle porte sur le compte affiché (et non toute la base), comme l'onglet Opérations : un compte neuf à côté d'un compte rempli a le même besoin.
**Complément (même séance).** Le Budget vide citait « ✏️ Définir / modifier le budget », un bouton qui s'appelle « ➕ Ajouter un budget… » : phrase corrigée, test d'abord (`test_budget_vide_nomme_le_bouton_tel_qu_il_apparait`, échec avant), suite complète 1436 passés, capture refaite en clair et en sombre.
**Reste.** Le relevé d'exemple `docs/exemples/releve-exemple.csv` n'est pas cité : il n'est pas livré avec l'exe.

## 03-12-2026 — Menu de gauche entier quand sa barre de défilement apparaît

**Fait.** Défaut relevé par l'analyse du 16-10-2026 : dans une fenêtre basse (ou en taille « Grande »), la barre de défilement verticale du menu prenait sa place dans les 212 px du cadre, et le menu était rogné de 14 px à droite. Le cadre suit maintenant la barre (`rangeChanged`, dans `ui/main_window.py`) : 212 + largeur de la barre tant qu'elle est là, 212 px sinon. Test écrit d'abord : `test_menu_de_gauche_entier_quand_sa_barre_de_defilement_apparait` (`tests/test_ui_smoke.py`), échec avant (198 px visibles sur 212), réussite après. Suite complète : 1433 passés. Essai en vraie fenêtre (vraies polices), sur une copie de base dans un dossier d'essai : 212 px visibles sur 212 en clair et en sombre (fenêtre de 500 px de haut), en taille Grande et en normale à 1280 × 689 ; largeur minimale de la fenêtre 1188 px (1193 en Grande), sous 1280. Captures avant / après prises, gardées hors du dépôt. Commit local, rien poussé, pas de nouvel exe.
**Pourquoi.** Le bord droit des boutons était coupé sur un portable ou en grande police ; élargir le cadre seulement quand la barre est là garde 212 px sur un grand écran, comme le veut la charte.
**Reste.** Le Photovoltaïque et Recharges VE construisent leur menu de la même façon (cadre de largeur fixe) : même défaut probable, non mesuré, non corrigé. Prochain exe : numéro de version et journal de version de `constants.py` à compléter.

## 03-12-2026 — 1.42.32 installée chez l'auteur (période au choix, saisie enchaînée, imports)

**Fait.** Avec l'accord de l'auteur. Pécule était fermé. Copie `comptes-avant-1.42.32.db` posée dans `sauvegardes\` (empreinte identique à la base), ancien exe gardé sous `Pecule.exe.avant-1.42.32`, nouvel exe copié, `_internal` recopié (robocopy code 3 : fichiers copiés et anciens retirés). Base identique après la copie (empreinte SHA-256). Premier lancement : titre « v1.42.32 », fermeture normale ; mêmes nombres d'opérations, total, parts de ventilation et factures jointes avant et après.
**Pourquoi.** Demande de l'auteur, une fois l'exe reconstruit avec les corrections d'import.
**Reste.** Avec l'accord de l'auteur, les trois plus anciens exe (`avant-1.42.29`, `avant-1.42.30`, `avant-1.42.31`) sont partis à la Corbeille le même jour ; seul `Pecule.exe.avant-1.42.32` reste comme filet. Essai à la main de la période au choix et d'un import. Rien poussé.

## 03-12-2026 — Imports : dernière opération QIF gardée, montants « 1,250 » signalés

**Fait.** Deux défauts relevés par l'analyse critique du 25-11. (1) QIF : un fichier qui ne se termine pas par « ^ » perdait sa dernière opération sans un mot (`qif_import.py`) ; elle est gardée, et signalée si elle est illisible. (2) CSV et QIF : un montant à trois chiffres après un seul séparateur (« 1,250 ») reste lu comme des milliers, mais le compte rendu d'import cite chaque ligne concernée (« lu comme -1 250,00 € ») et demande de la vérifier (`lu_en_milliers` dans `csv_import.py`, `texte_milliers` dans `ui/main_window.py`). « 1.250,00 » ou « 1.250.000 », sans ambiguïté, ne sont pas signalés ; l'OFX n'est pas concerné. Notice complétée. Tests écrits d'abord : `tests/test_import_qif_fin_et_milliers.py`, 10 échecs sur 11 avant, 11 réussites après. Suite complète : 1432 passés. Essai par programme dans une vraie fenêtre, sur une copie de la base de l'auteur (vraie base inchangée, empreinte SHA-256 vérifiée) : les 3 opérations d'essai importées, dont la dernière du QIF ; compte rendu vu à l'écran. Contrôle avant livraison : prêt (seul point : l'invite « Échéances du mois » du pilote, déjà connue). Commit local 4597733, rien poussé.
**Pourquoi.** Chantier choisi par l'auteur : des données fausses sans avertissement passent avant le reste. La règle des milliers est gardée, parce que « 1.250 » veut souvent dire 1 250 € ; la changer risquait de fausser des relevés qui marchent.
**Reste.** Exe 1.42.32 reconstruit le même jour avec ces corrections, à la demande de l'auteur (`dist\Pecule`, 17:39) : `lu_en_milliers` et `texte_milliers` retrouvés dans les modules de l'exe ; lancé sur une copie de la base, titre « v1.42.32 », fermeture normale, vraie base inchangée (empreinte). PAS déployé : accord de l'auteur toujours attendu. Pas de vérification avec un vrai relevé de banque à trois décimales (aucun connu).

## 03-12-2026 — Saisie enchaînée et changement de compte : retour d'un utilisateur

**Fait.** Trois points d'un retour d'utilisateur du 03-12. (1) « Enregistrer et nouvelle » : la fenêtre suivante reprend la date de l'opération qu'on vient d'enregistrer au lieu du jour même (aussi après « Dupliquer… ») ; un nouveau clic sur « Nouvelle » repart du jour. (2) Changer de compte garde la période de la barre du haut si elle existe dans l'autre compte, sinon retour au mois en cours (avant : toujours le mois en cours). (3) Raccourci « 30 derniers jours » dans la fenêtre « Du … au … » de l'onglet Opérations. Tests écrits d'abord : `tests/test_enregistrer_et_nouvelle_date.py` (2 échecs sur 4 avant), `tests/test_periode_changement_de_compte.py` (2 échecs sur 3 avant), raccourci dans `tests/test_periode_au_choix.py`. Suite complète : 1421 passés. Essai dans une vraie fenêtre sur une copie de la base de l'auteur : 2e fenêtre ouverte au 15/10/2026 après une saisie à cette date ; juin 2026 gardé en passant d'un compte à l'autre. Notice complétée. Ajouté à la 1.42.32, pas encore déployée. Commit local 5e55dc6, rien poussé.
**Pourquoi.** L'auteur a choisi ce retour comme chantier suivant ; pour la période gardée, il a confirmé que l'utilisateur la voulait gardée (le code la remettait exprès au mois en cours).
**Reste.** Les « 30 derniers jours » ne valent que pour l'onglet Opérations, pas pour la barre du haut (Bilan, Budget) : à dire à l'utilisateur. Déploiement de la 1.42.32 : attend l'accord de l'auteur.

## 03-12-2026 — Période au choix dans l'onglet Opérations ; version 1.42.32 construite

**Fait.** Bouton « 📅 Du … au … » dans la rangée des filtres de l'onglet Opérations : une petite fenêtre avec deux dates (calendrier, JJ/MM/AAAA) et trois raccourcis (3 derniers mois, depuis le début de l'année, depuis le 1er du mois affiché) ; une date « Au » avant la date « Du » est refusée, avec un message dans la fenêtre. Une fois validée, une ligne jaune « Période au choix : du … au … » s'affiche au-dessus de la liste, avec « ✕ Revenir à la barre du haut » ; tant qu'elle est là, la barre du haut ne commande plus cet onglet (Bilan, Budget et Catégories la suivent toujours). Les autres filtres s'ajoutent, la date suit le mode opération / valeur, « Non pointées » garde toutes les périodes, le compteur cite la période, l'export CSV et l'impression « Opérations affichées » suivent, le solde de chaque ligne ne change pas. Rien n'est retenu d'un lancement à l'autre ; la base n'est pas touchée. Nouveau module `comptesbudget/ui/periode_au_choix.py`, 15 tests dans `tests/test_periode_au_choix.py` (15 échecs avant le code, 15 réussites après). Suite complète : 1414 passés. Essai dans la vraie fenêtre sur une copie de la base de l'auteur, en clair et en sombre ; largeur minimale de la fenêtre : 1174 px (moins de 1280). Paragraphe ajouté à la notice (onglet Opérations, période, impression). Numéro 1.42.32. Commits locaux, rien poussé.
**Pourquoi.** Demande d'un utilisateur du 24-11-2026 (virements et chèques à cheval sur deux ou trois mois). L'auteur a choisi le 03-12 une période propre à l'onglet Opérations plutôt que dans la barre du haut, parce que le Bilan et le Budget raisonnent en mois entiers.
**Reste.** Exe 1.42.32 construit, à déployer chez l'auteur seulement après son accord (fait le même jour, voir plus haut). Rien n'est vérifié à la main par un clic réel dans la fenêtre de dates (essai piloté par programme). À dire à l'utilisateur à la sortie de janvier. Vérifié ensuite : la liste « Compte » qui chevauchait l'onglet « Bilan » sur les premières captures venait de la capture sans affichage ; sur une vraie fenêtre affichée (clair et sombre), les deux sont côte à côte, rien à corriger.

## 03-12-2026 — Barre d'espace : vérification en fin de séance, rien de nouveau à corriger

**Fait.** Une autre séance avait noté « rien de corrigé » : c'était faux, la correction était déjà dans `main` (commit 4dad22c). Vérifié : le test échoue sur le code d'avant (2 échecs) et passe sur le code actuel (2 réussites). Suite complète : 1398 passés. Aucun code modifié, rien commité ni poussé.
**Pourquoi.** Demande de correction ; le travail était déjà fait, la vérification a suffi.
**Reste.** Confirmer à la main sur un vrai écran avant la sortie de janvier (ligne ajoutée dans Notion).

## 03-12-2026 — Barre d'espace dans Catégorie et Sous-catégorie : bug corrigé

**Fait.** Correction dans `garder_la_frappe` (`comptesbudget/ui/dialogs.py`) : la fonction comparait la frappe rognée (sans espaces en bout), donc une espace tapée en fin de mot était effacée aussitôt. Elle compare maintenant la frappe telle quelle. Le bug touchait aussi les autres fenêtres qui utilisent cette fonction (recurrence, règle, reclassement en masse). Test `tests/test_espace_categories.py` : passait de 2 échecs à 2 réussites. Suite complète : 1398 passés, 0 échoué.

**Signalement d'un utilisateur (03-12) : dans « Nouvelle opération », la barre d'espace ne s'écrit pas dans les champs Catégorie et Sous-catégorie. Reproduit par le test `tests/test_espace_categories.py` (deux tests, simulent la frappe au clavier : « Petits frais » dans Catégorie, « Petit outil 2 » dans Sous-catégorie). Lancé avec `py -m pytest` : 2 échecs sur 2 ; l'échec est bien « Petitsfrais » au lieu de « Petits frais » (l'espace disparaît, pas d'erreur d'import). Aucune correction faite.
**Pourquoi.** Règle : tout bug se reproduit d'abord par un test qui échoue. Pistes écartées pendant la recherche : le complétiseur de la case (le bug persiste sans lui) ; un simple QLineEdit et un QComboBox nu acceptent bien l'espace, donc le problème vient de la fenêtre `TxDialog` elle-même. Cause trouvée : `garder_la_frappe`, voir ci-dessus. Le test simule la frappe avec QTest, non sur un vrai écran.
**Reste.** Confirmer à la main sur un vrai écran (version 1.42.31 ou plus récente) avant la sortie. L'utilisateur a confirmé la bonne version : le bug existe dans la 1.42.29 publique. Réponse à l'utilisateur : mail déjà envoyé par l'auteur. Commité en local (4dad22c), rien poussé (rectifié le 03-12-2026 : l'entrée disait « rien commité »).

## 01-12-2026 — Retours d'utilisateurs après la 1.42.29 : priorités de janvier

**Fait.** Lecture des nouveaux messages de la boîte de l'auteur. Brouillon de réponse créé (non envoyé) pour un utilisateur qui confirme que la mise à jour 1.42.29 fonctionne ; il y rappelle que la ventilation reste prévue pour début janvier, sans date précise. PROJET.md : ligne « Affichage des opérations sur une période au choix » ajoutée à la feuille de route, et priorité de l'auteur ajoutée à la ventilation.
**Pourquoi.** Décision de l'auteur : ventilation des opérations et période au choix sont prioritaires pour la sortie de début janvier 2027. Plusieurs utilisateurs les demandent (virements et chèques à cheval sur deux ou trois mois).
**Reste.** Période au choix : pas commencée ; à présenter à l'auteur avant de coder (choix de dates dans l'onglet Opérations ; export et impression suivent-ils la même période ?). Rappeler aux utilisateurs qui les ont demandées, à la sortie. Suite le même jour : un remerciement envoyé à un utilisateur pour la colonne Solde ; la réponse de l'auteur à un autre utilisateur (retour sur la 1.42.29, mot de passe proposé) est partie. Rien poussé.

## 01-12-2026 — Mot de passe facultatif : base chiffrée choisie, essai de SQLCipher

**Fait.** Proposition écrite (hors dépôt) pour un mot de passe facultatif. Deux voies comparées : un verrou à l'ouverture (fichier resté lisible) ou une base chiffrée. Paquet `sqlcipher3` (licence zlib) examiné sur PyPI : versions récentes, paquets tout prêts pour Python 3.14 sous Windows et Linux ; `pysqlcipher3` (abandonné) et `sqlcipher3-binary` (pas de Windows pour 3.14) écartés. Avec l'accord de l'auteur, `sqlcipher3` installé et essayé à part, sur une base de test aux montants inventés : SQLCipher 4.20.0, 7 essais sur 7 avec Python puis dans un exe PyInstaller 6.22.2 (bon mot de passe accepté, mauvais refusé, fichier illisible par sqlite3, aucun libellé dans le fichier brut, changement de mot de passe, conversion d'une base en clair sans perte). Environ 6 Mo de plus dans l'exe. Le code de Pécule n'est pas touché.
**Pourquoi.** Demande de l'auteur. Décision : base chiffrée avec clé de secours, désactivée par défaut, avertissement obligatoire sur la perte du mot de passe. Le simple verrou est écarté : dans une appli au code public, il se contourne en deux minutes.
**Reste.** Prévu pour la sortie qui suit celle de janvier 2027. Avant de coder : ajouter `sqlcipher3` aux dépendances, l'essayer sous Linux, faire taire les messages anglais de SQLCipher sur un mauvais mot de passe, réunir les ouvertures de la base en un seul point, prévoir les outils qui écrivent dans la base. Une ancienne sauvegarde se rouvrira avec le mot de passe de son époque : à écrire dans la Notice. Exigence de l'auteur : la fonction reste facultative pour toujours (aucune question au démarrage, base non chiffrée ouverte comme avant, gardé par un test). Prévenir l'utilisateur qui l'a proposée que c'est décidé, au prochain échange.

## 01-12-2026 — 1.42.31 installée chez l'auteur (factures jointes)

**Fait.** Numéro passé à 1.42.31 (`constants.py`, en-tête de `Lisez-moi.txt`, commit `778eaa1`). Contrôle avant livraison : 1 396 tests sur 1 396, ruff propre, confidentialité sans remarque, Notice à jour. Exe construit sans le `.bat` ; `rapprocher_dossier`, `RapprocherFacturesDialog`, `joindre_facture`, `ventiler_selection` et le numéro retrouvés dans les modules de l'exe. Lancé sur une copie de la base de l'auteur : titre « v1.42.31 », table `pieces_jointes` créée, opérations, total et parts inchangés, fermeture normale. Déployé dans le dossier d'usage : ancien exe gardé sous `Pecule.exe.avant-1.42.31`, `_internal` recopié (robocopy code 1), base identique (empreinte SHA-256), copie `comptes-avant-1.42.31.db` posée dans `sauvegardes\`. Premier lancement : titre « v1.42.31 », fermeture normale, mêmes opérations, même total, mêmes parts, table des factures créée, vide.
**Pourquoi.** Demande de l'auteur : relier ses factures dès maintenant.
**Reste.** Rapprocher le dossier de factures depuis la fenêtre (essai sur copie : 22 sur 25). Trois anciens exe dans le dossier d'usage (`avant-1.42.29`, `avant-1.42.30`, `avant-1.42.31`) : les deux premiers peuvent partir à la Corbeille, avec l'accord de l'auteur. Factures dans l'export JSON et la sauvegarde du jour ; 📎 dans la Recherche. Rien poussé.

## 01-12-2026 — Pièces jointes dans `main`, Notice écrite

**Fait.** `main` avancée sur `report-pieces-jointes` (avance directe, sans nouveau conflit). Notice : partie « 📎 Joindre une facture à une opération » après la ventilation (joindre, ouvrir, retirer, bouton « Rapprocher des factures » et ce qu'il lit dans le nom des fichiers, paiement en 3 ou 4 fois, débit groupé, opération supprimée) ; partie « Sauvegarde des données » : le dossier `pieces\`, emporté par la sauvegarde externe, pas encore par la sauvegarde du jour ni par l'export vers une autre installation (vérifié dans `backup_db`). Contrôle avant livraison : « Prêt » sauf le numéro (déjà celui de l'exe installé, à monter au prochain exe) et la boîte « Échéances du mois » du pilote ; 1 396 tests sur 1 396, ruff propre, confidentialité sans remarque.
**Pourquoi.** Accord de l'auteur pour la fusion.
**Reste.** Prochain exe : nouveau numéro. Avant la sortie de janvier : factures dans l'export et la fusion JSON, et dans la sauvegarde du jour ; 📎 dans la Recherche ; changement de `sauvegarde_externe.py` à reporter dans le module commun. Branches `essai-pieces-jointes` et `report-pieces-jointes` gardées. Rien poussé.

## 01-12-2026 — Pièces jointes reportées après la ventilation (branche de travail)

**Fait.** Branche `report-pieces-jointes` tirée de `main`, avec la fusion de `essai-pieces-jointes` en un commit (`2d887e3`). Deux conflits résolus en gardant les deux nouveautés : dans `ui/models.py`, le 📎 devant le libellé et la flèche des parts devant la catégorie sur la même ligne ; dans `ui/views/operations.py`, le chargement des parts et des pièces, et les entrées « Ventiler » et « Joindre / Ouvrir / Retirer » du clic droit. Nouveau test : une opération ventilée avec une facture jointe montre les deux et propose les deux actions. Suite complète : 1 396 tests sur 1 396 ; ruff propre ; contrôle avant livraison sans mot interdit. Essai sur une copie de la base de l'auteur : sur 25 factures d'un même marchand, 22 rapprochées par « Rapprocher des factures » (17 montant exact, 3 en plusieurs fois, 2 payées par un seul débit), 3 sans opération ; nombre d'opérations, total et parts de ventilation inchangés.
**Pourquoi.** Demande de l'auteur : pouvoir relier ses factures à ses opérations.
**Reste.** `main` n'est pas touchée : fusionner la branche quand l'auteur l'aura validée. Avant un exe : Notice (pièces jointes), nouveau numéro. Avant la sortie de janvier : les factures ne voyagent pas dans l'export et la fusion JSON ; la sauvegarde automatique du jour ne copie que la base (la sauvegarde externe copie bien le dossier `pieces`) ; 📎 absent de la Recherche ; changement de `sauvegarde_externe.py` à reporter dans le module commun des deux autres applis. Rien poussé, aucun exe.

## 01-12-2026 — 1.42.30 installée chez l'auteur (ventilation, clic droit du Bilan)

**Fait.** Numéro passé à 1.42.30 (`constants.py`, en-tête de `Lisez-moi.txt`). Notice : le clic droit sur les listes du Bilan, et le bandeau « Encours carte bancaire » tel qu'il est maintenant (montant du prochain prélèvement dans le titre, paiements en plusieurs fois au bout, phrase du reste au survol, clic droit sur le bandeau). Contrôle avant livraison : confidentialité sans remarque, 1 349 tests sur 1 349. Exe construit sans le `.bat` ; ventilation, clic droit et numéro retrouvés dans les modules de l'exe ; lancé sur une copie de la base de démonstration (titre « v1.42.30 », table des parts créée). Déployé dans le dossier d'usage : ancien exe gardé sous `Pecule.exe.avant-1.42.30`, base identique (empreinte SHA-256) après la copie ; copie de la base posée dans `sauvegardes\` avant le premier lancement. Premier lancement : titre « v1.42.30 », fermeture normale, même nombre d'opérations et même total qu'avant, table `parts_operation` ajoutée, vide.
**Pourquoi.** Demande de l'auteur : installer chez lui la version de janvier telle qu'elle est.
**Reste.** Essai à la main de la ventilation et des clics droits sur les vraies données. Deux anciens exe dans le dossier d'usage (`avant-1.42.29`, `avant-1.42.30`) : le premier peut partir à la Corbeille, avec l'accord de l'auteur. Nouveautés de `Lisez-moi.txt` et README à compléter à la sortie de janvier. Rien poussé.

## 01-12-2026 — Ventilation et clic droit du Bilan reportés sur `main`

**Fait.** Deux branches d'essai fusionnées dans `main`, en local : `essai-ventilation` (commit `cdee8ad`), puis `essai-clic-categorie` (commit `3582e7f`). Un seul conflit, dans `ui/views/bilan.py` : les analyses par catégorie lisent la liste dépliée et passent par le filtre commun `_analyse`. Les fenêtres du clic droit (catégorie, sources de revenus, plus grosses dépenses) lisent aussi la liste dépliée : une opération ventilée y figure par ses parts, et le total reste égal à la ligne du Bilan (3 tests écrits d'abord, en échec, puis corrigés). Suite complète : 1 330 sur 1 330 après la ventilation, 1 349 sur 1 349 après le clic droit ; `ruff --select F` sans erreur. Base d'essai créée avec le code d'avant (3 opérations), ouverte avec le nouveau : la table `parts_operation` se crée, les opérations restent intactes, des parts enregistrées sont relues après réouverture.
**Pourquoi.** Préparer la mise à jour de janvier 2027 ; choix de l'auteur : seulement les deux branches prêtes.
**Reste.** `essai-pieces-jointes` reste à part : Notice, export et fusion JSON, sauvegarde du jour, 📎 dans la Recherche, module commun `sauvegarde_externe.py` ; à son report, conflits connus dans `ui/models.py` et `ui/views/operations.py`. Essai à la main de la version de janvier. Le contrôle avant livraison a trouvé le prénom de l'auteur dans 9 commentaires venus du clic droit : remplacé par « l'auteur ». Il restait dans l'historique de 8 commits non publiés : à la demande de l'auteur, les deux reports ont été refaits en un commit chacun (`cdee8ad`, `3582e7f`), même contenu ; l'ancien historique est gardé sur la branche locale `sauvegarde-main-avant-ecrasement-01-12-2026`. Rien poussé, aucun exe, branches et dossiers d'essai gardés.

## 01-12-2026 — Import : un frais « débit différé » n'est plus écarté

**Fait.** À l'import, toute ligne contenant « débit différé » (ou « dépenses carte ») était écartée comme récapitulatif de la carte, sauf si elle contenait « cotisation » ou « fourniture ». Un frais de la banque comme « FRAIS … DEBIT DIFFERE » disparaissait donc sans un mot. « frais », « commission » et « retard » rejoignent les mots protégés (`MOTIFS_JAMAIS_RECAP`, `csv_import.py`). Test `test_import_garde_un_frais_qui_parle_de_debit_differe` (4 libellés inventés, vu en échec d'abord) : le frais est importé et le vrai récapitulatif du même relevé reste écarté. Suite complète : 1 242 tests sur 1 242 ; ruff (`--select F comptesbudget`) propre.
**Pourquoi.** Défaut relevé par l'analyse critique du 25-11-2026, corrigé après la sortie comme décidé par l'auteur.
**Reste.** Commit local seulement, ni exe ni push. Le reste de l'analyse critique : dernière opération QIF sans `^`, montant à trois décimales, versions de construction non figées.

## 01-12-2026 — Sortie publique de la 1.42.29

**Fait.** Notes de la 1.42.29 complétées par les fenêtres « À propos de Pécule » et « À propos de l'auteur » (commit `cd05472`). Manifeste Scoop passé à 1.42.29, adresse et empreinte de l'archive (`d925193`). Manifestes Winget de la 1.42.29 créés à partir de ceux de la 1.41.28 (numéro, date, adresse, empreinte), exigés par `test_manifestes_distribution.py` (`27dcf5c`) ; `winget validate` les accepte. Contrôle `--publication` : 1 238 tests sur 1 238, ruff propre, numéro à ses 7 emplacements ; seul bloquant restant, les 4 anciens messages de commit déjà publics (décision du 29-11 : on les laisse). Push de `main`, release `v1.42.29` (ni brouillon ni préversion, « latest ») avec `Pecule-Setup.exe` et `Pecule-1.42.29-win64.zip`. Contrôles : les deux fichiers retéléchargés ont les empreintes attendues ; installation d'essai par Scoop (empreinte vérifiée par Scoop, 1.42.29) puis désinstallation ; site en ligne à 1.42.29, sans AppImage. Demande Winget ouverte : microsoft/winget-pkgs#493770.
**Pourquoi.** Sortie mensuelle prévue le 01-12 ; version Windows seule.
**Reste.** Suivre la demande Winget sans relancer ; ne pas toucher à la release `v1.41.28` tant que la 1.42.29 n'est pas dans le catalogue. Annonce envoyée le jour même par mail à l'annuaire PC Astuces et aux 13 utilisateurs qui avaient laissé une adresse (chacun sait si sa demande y est) ; vérifier que la fiche de l'annuaire passe à 1.42.29. Gratilog : annonce postée dans le fil et demande de mise à jour de la fiche envoyée ; la fiche disait que chaque compte a ses propres règles de catégorisation, alors qu'elles sont communes (la table `rules` n'a pas de colonne de compte) : corrigé dans la demande, à relire après validation. Après la sortie : retirer le réglage inerte `plafond_encours_carte`, protéger les frais « débit différé » à l'import, reporter les branches d'essai sur `main`. Non vérifiés : mise à jour par-dessus une installation, appli installée lancée sur de vraies données. Copie locale du catalogue Scoop de Pécule à refaire (`scoop bucket rm` puis ajout). Date de la version Linux à fixer.

## 30-11-2026 — Version Linux retirée de la sortie du 01-12

**Fait.** PC-LINUX a d'abord noté le choix d'une AppImage jointe à la release Windows, puis le retour à une release Linux séparée, qui aurait laissé les liens `releases/latest/download/…` du site et du README sur une page d'erreur. L'auteur a tranché : pas de version Linux le 01-12. Le commit du 19-11 qui l'avait remise (`9fe1f86`) est défait : site et README sans AppImage ni « Linux » (numéro 1.42.29 gardé), notes de la 1.42.29 sans la section « Pécule pour Linux », test `test_un_seul_nom_pour_l_appimage` revenu à sa forme souple du 14-11. Commit `19cc167`. Page du site vérifiée : aucun lien AppImage, aucun « Linux », deux liens vers l'installeur Windows. Contrôle `--publication` : tests 1 238 sur 1 238, ruff propre ; restent bloquants le manifeste Scoop (prévu le jour J) et les 4 messages de commit déjà publics (décision du 29-11). Compte rendu `COMPTE-RENDU-WINDOWS-30-11-2026-sortie-linux-annulee.md` écrit pour PC-LINUX : ne rien publier, tout garder.
**Pourquoi.** Faire simple la veille de la sortie, plutôt que de changer le site pour une release Linux séparée.
**Reste.** PC-LINUX était déjà prévenu par l'auteur : le compte rendu d'annulation reste dans le dossier Linux, non envoyé. Date de la sortie Linux, et façon de la publier, à fixer par l'auteur.

## 30-11-2026 — Compte rendu de contrôle pour PC-LINUX avant la sortie

**Fait.** Compte rendu `COMPTE-RENDU-WINDOWS-30-11-2026-controle-avant-sortie.md` écrit dans le dossier Linux, envoyé par LocalSend et reçu sur PC-LINUX le jour même. Il dit que Windows sort en 1.42.29 sans changement de fonctionnement depuis le compte rendu du 19-11, et demande à PC-LINUX huit contrôles sans rien modifier : version, état git, les trois corrections du 19-11, suite de tests, construction dans Ubuntu 22.04 (`construire_linux_compatible.sh`), portrait et dictionnaires dans l'AppImage, nom `Pecule-x86_64.AppImage`, de quoi publier. Seule correction proposée : retirer le prénom de l'auteur des commentaires et docstrings du code Linux, comme ici le 20-11.
**Pourquoi.** S'assurer que la version Linux est prête avant la sortie commune du 01-12 ; le lien AppImage du site renvoie une erreur tant que le fichier n'est pas joint à la release.
**Réponse de PC-LINUX (même jour).** Rangée dans le dossier Linux. Version Linux 1.0.2, 1 238 tests sur 1 238 dans Ubuntu 22.04, trois corrections du 19-11 présentes, AppImage construite en mode compatible. Prénom retiré de 19 lignes avec l'accord de l'auteur, AppImage reconstruite. Décision de l'auteur : l'AppImage est jointe à la release `v1.42.29` de Windows (pas de release Linux séparée), pour que le lien du site marche tel quel.
**Reste.** Le 01-12 : pc-bureau crée `v1.42.29` (ni brouillon ni préversion, sinon elle n'est pas « latest »), puis PC-LINUX lance `publier.sh` après accord. Le lien du bouton « Voir les versions Linux » (propre au code Linux) visait peut-être une release `linux-v…` qui n'existera pas : compte rendu `COMPTE-RENDU-WINDOWS-30-11-2026-lien-versions-linux.md` envoyé par LocalSend et reçu sur PC-LINUX ; réponse attendue. Le code de PC-LINUX n'a pas été vu d'ici.

## 29-11-2026 — Sortie du 01-12 préparée : versions, captures, exe et installeur

**Fait.** Contrôle `--publication` relancé plusieurs fois. Versions alignées sur 1.42.29 (README, site, notes renommées en `notes-version-1.42.29.md`), commit `f985118`. Captures de la vitrine (`docs/media/promo_*.png`) refaites avec `outils/captures_promo.py` : elles affichaient encore 1.42.22, commit `293d136`. Garde de l'archive (`outils/faire_archive.py`) : `.png`, `.typed` et `.gz` ajoutés à `DANS_INTERNAL` (portrait de l'auteur, marqueur `py.typed`, dictionnaires du correcteur), commit `2f2dda3`. Exe 1.42.29 construit depuis `main`, lancé dans une copie d'essai (titre « Pécule - v1.42.29 »). Archive `Pecule-1.42.29-win64.zip` : 196 fichiers, zip testé, SHA-256 `c5528bd9…bc98`. Installeur `Pecule-Setup.exe` (Inno Setup 6.7.3) : SHA-256 `87d0c964…41d2e8`, non signé. Test d'installation silencieux dans un dossier d'essai : installation et désinstallation propres, registre et menu Démarrer nettoyés, base réelle inchangée. Tests 1238 sur 1238, ruff propre.
**Pourquoi.** Préparer la sortie du 01-12. Le numéro reste 1.42.29 : depuis l'exe déployé, seuls des commentaires et des docstrings ont changé (vérifié par `git diff`).
**Reste.** Jour J : manifeste Scoop (version, URL, SHA-256 du zip), puis commit, push et release `v1.42.29` avec `Pecule-Setup.exe` et le zip, après feu vert de l'auteur. Non testés : une mise à jour par-dessus une installation, le lancement de l'appli installée avec des données. Le contrôle signale 4 messages de commit déjà publics (prénom et montants réels) : décision du 29-11, on les laisse. Une réécriture avec push forcé ne les retirerait pas : les étiquettes publiées contiennent les mêmes commits.

## 21-11-2026 — Pièces jointes : paiement en plusieurs fois, débits groupés

**Fait.** Sur `essai-pieces-jointes` (commit local, rien sur `main`). Essai de l'auteur sur une copie de sa base (24 factures d'un marchand en ligne) : 16 trouvées au montant exact, 8 non. Le rapprochement reconnaît maintenant trois autres cas. **Paiement en 3 ou 4 fois** : échéances égales au centime, la première à quelques jours de la facture, les suivantes à 20 à 40 jours d'écart, total entre le prix et le prix + 3,5 % (frais) ; une série incomplète n'est pas proposée ; la facture est jointe à chaque échéance. **Plusieurs factures du même jour payées par un seul débit** (somme au centime). **La date la plus proche l'emporte** quand deux factures de même montant visent une seule opération (avant, la première venue la prenait). Enfin, une facture **déjà jointe** (reconnue par son contenu, même renommée) n'est plus annoncée « aucune opération trouvée » : un 4 fois joint à la main à sa première échéance se complète, une facture entièrement jointe est dite « déjà jointe ». Résultat sur la copie : 21 sur 24 ; les 3 restantes sont payées avec un article dont la facture manque. Tests : 15 nouveaux (45 pour les pièces jointes) ; suite complète 1 284 sur 1 284. Les tests écrits d'abord avec les montants réels de l'essai ont été repassés en valeurs inventées et rondes avant le commit.
**Essai à la main.** Fait dans la vraie fenêtre, sur la copie : bouton « Rapprocher des factures », dossier choisi, 21 cochées sur 24, « Joindre les factures cochées » ; 30 copies dans `pieces` (21 factures, dont 3 sur 4 échéances et 2 sur un même débit), 29 opérations avec 📎, visibles aussitôt dans la liste. Vraie base intacte.
**Pourquoi.** Remarque de l'auteur : certaines factures sont payées en 4 fois.
**Reste.** Export JSON, Notice, report sur `main` après le 01-12. Rien poussé, rien installé.

## 21-11-2026 — Pièces jointes : joindre une facture à une opération (branche d'essai)

**Fait.** Nouvelle branche `essai-pieces-jointes` (dossier `F:\Projets\Pecule\Pecule-pieces-jointes`), rien sur `main`. Une facture (PDF ou image png/jpg) est **copiée** dans un dossier `pieces` à côté de la base ; une table `pieces_jointes` (créée à l'ouverture, sans toucher aux données existantes) la relie à son opération. Onglet Opérations : clic droit « 📎 Joindre une facture… », « 📄 Ouvrir », « ✖ Retirer… » (confirmation, seule la copie est effacée, l'original n'est jamais touché) ; 📎 devant le libellé d'une opération qui a une facture. Bouton « 📎 Rapprocher des factures » : on choisit un dossier, Pécule lit la date et le montant dans le **nom** des fichiers (`Boutique_2026-03-01_120,00EUR.pdf`, aussi les noms avec heure ou suffixe), cherche la dépense de même montant de 3 jours avant à 30 jours après, et propose ; un candidat unique est coché d'avance, plusieurs candidats attendent le choix de l'utilisateur, rien n'est joint sans coche. Sauvegarde externe : emporte aussi le dossier `pieces`, vérifié fichier par fichier (paramètre facultatif `dossiers` de `sauvegarde_externe.sauvegarder`, sans effet pour les autres appels). Une opération supprimée garde ses pièces pour que « ↩ Annuler » les rende ; elles sont effacées à l'ouverture suivante. Tests : 30 nouveaux, vus en échec d'abord ; suite complète 1 261 sur 1 261 (avant l'ajout des 8 tests d'écran, passés à part). Écran vérifié en image, clair et sombre, avec des données inventées.
**Pourquoi.** Demande de l'auteur du 21-11-2026 ; choix « copier dans les données » plutôt qu'un simple chemin, qui casserait au premier rangement des fichiers.
**Reste.** Pas dans l'export ni la fusion JSON (les factures restent sur le PC où elles ont été jointes) ; pas dans la sauvegarde automatique du jour (base seule) ; pas de 📎 dans la Recherche globale ; Notice à écrire ; `sauvegarde_externe.py` est un module commun aux trois applis : l'ajout reste propre à Pécule tant qu'il n'est pas reporté. Essai à la main dans la vraie fenêtre, puis report sur `main` après la sortie du 01-12. Rien poussé, rien installé.

## 21-11-2026 — Ventilation : la Notice l'explique ; branche d'essai complète

**Fait.** Commit sur `essai-ventilation`. Nouvelle section de la Notice, « ✂ Ventiler une opération entre plusieurs catégories », dans « Les onglets » après Opérations : comment ventiler (clic droit, la première part prend le reste), ce qui change (Budget, Catégories, Bilan, rapport mensuel comptent chaque part) et ce qui ne change pas (solde, pointage, rapprochement), l'étiquette et le dépliage dans la liste, le montant modifié et le message « Ventilation ajustée », « Ne plus ventiler », « ↩ Annuler la suppression », les traitements en masse, les exports CSV et vers une autre installation, et la limite des opérations récurrentes. Un test relie les libellés cités à ceux de l'appli (menu du clic droit lu tel qu'il s'affiche). Page vérifiée en image. Suite complète 1 326 sur 1 326.
**Pourquoi.** Dernier point ouvert de la ventilation : la Notice fait partie de la livraison.
**Reste.** Reporter la branche sur `main` pour la mise à jour de début janvier 2027 (après la sortie du 01-12), puis prévenir l'utilisateur qui l'a demandée. Rien poussé, rien installé.

## 21-11-2026 — Ventilation : mode sombre de la fenêtre « Ventiler » vérifié

**Fait.** Aperçus de la fenêtre avec le vrai thème, en clair et en sombre, parts justes puis parts qui dépassent le montant : textes lisibles, première part (calculée) distinguée par un fond un cran plus foncé, message d'erreur rouge clair, « Enregistrer » grisé. Toutes les couleurs viennent de la palette `T` : rien à corriger. Un test de garde refuse désormais toute couleur écrite en dur dans `_LignePart` et `VentilationDialog`. Suite complète 1 325 sur 1 325 (commit sur `essai-ventilation`).
**Pourquoi.** Point resté ouvert depuis le 20-11.
**Reste.** La Notice (expliquer la ventilation), puis le report sur `main` pour la mise à jour de début janvier 2027. Rien poussé, rien installé.

## 21-11-2026 — Ventilation et Prévisionnel : diagnostic, rien à corriger

**Fait.** Lecture du code du Prévisionnel sur `essai-ventilation`, sans modification. Ses calculs (occurrences à venir, totaux, découvert annoncé par le Bilan) et le rapprochement échéance ↔ opération portent sur les opérations entières, que la ventilation ne change pas. Une échéance prévue ventilée à la main garde ses parts quand l'import la complète (`update_tx` les ajuste au montant réel ; vérifié par le code et les tests, pas par un vrai import).
**Décision.** Une opération récurrente ne peut pas porter de ventilation : « Générer les échéances du mois » crée chaque mois l'opération avec la seule catégorie de la récurrence. L'auteur choisit d'attendre un vrai besoin (« plus tard »). Le jour venu, la voie recommandée est une ventilation enregistrée dans la récurrence (nouvelle table : changement de structure à présenter avant).
**Reste.** Mode sombre de la fenêtre « Ventiler », Notice. Rien poussé, rien installé.

## 21-11-2026 — Ventilation : export CSV détaillé, archivage vérifié

**Fait.** Commit sur `essai-ventilation`, rien sur `main`. Export CSV : toujours une ligne par opération, au montant total (les sommes et le Solde restent justes dans le tableur) ; une opération ventilée porte « Ventilée (2 catégories) » dans la colonne Catégorie et une dernière colonne « Ventilation » détaille ses parts (« Alimentation : -70,00 ; Maison — Entretien : -30,00 »). La colonne n'apparaît que si l'export compte une opération ventilée : sinon, format inchangé. Archivage : rien à corriger, archiver ne touche qu'à l'opération et ses parts la suivent (hors des calculs une fois archivée, visibles avec « Voir les archives », intactes au désarchivage) ; trois tests de garde l'assurent. Tests : 5 nouveaux (86 pour la ventilation) ; suite complète 1 324 sur 1 324.
**Pourquoi.** L'export écrivait la catégorie d'avant la ventilation, sans trace des parts.
**Reste.** Prévisionnel, Notice, mode sombre de la fenêtre « Ventiler ». Rien poussé, rien installé.

## 21-11-2026 — Ventilation : les parts voyagent dans l'export JSON

**Fait.** Commit sur `essai-ventilation`, rien sur `main`. L'export gagne une partie `parts_operation` ({id de l'opération : [parts]}). À la fusion, une opération prise dans le fichier (plus récente) y prend aussi ses parts ; aucune part dans le fichier = plus ventilée. Pour que cela tienne, ventiler, « Ne plus ventiler » et renommer une part rendent l'opération « modifiée maintenant ». Une suppression venue du fichier retire aussi les parts. Le contrôle d'avant fusion refuse un fichier dont les parts sont mal formées ou ne font pas le montant de leur opération. Écriture des parts réunie dans `_ecrire_parts` (ventiler, « Annuler », fusion). Tests : 10 nouveaux (81 pour la ventilation), vus en échec d'abord ; suite complète 1 319 sur 1 319.
**Compatibilité.** Un export d'avant (sans la partie) se fusionne comme avant et ne touche à aucune part. Un export de la branche lu par le code de `main` : contrôle sans remarque, opération reprise, parts ignorées (essai fait). `SYNC_VERSION` inchangé.
**Pourquoi.** Sans cela, une restauration depuis un export JSON perdait toutes les ventilations.
**Reste.** Archivage, export CSV (parts non détaillées), Prévisionnel, Notice, mode sombre de la fenêtre « Ventiler ». Rien poussé, rien installé.

## 21-11-2026 — Ventilation : « Annuler » une suppression remet aussi les parts

**Fait.** Commit sur `essai-ventilation`, rien sur `main`. Les copies gardées pour le bandeau « ↩ Annuler » contenaient déjà les parts (clé `_parts`), mais `restaurer_tx` ne gardait que les colonnes des opérations : un ticket ventilé supprimé puis rétabli revenait sans sa répartition. `restaurer_tx` réécrit désormais les parts avec leurs identifiants, rangs, catégories, montants et notes d'origine ; l'autre côté d'un virement supprimé en même temps garde aussi les siennes (relues avant la suppression). Tests : 2 nouveaux (71 pour la ventilation), vus en échec d'abord, dont le parcours complet Supprimer → Annuler dans l'onglet Opérations ; suite complète 1 309 sur 1 309.
**Pourquoi.** Point suivant le plus urgent de la ventilation, après le montant modifié.
**Reste.** La suppression des doublons (sans « Annuler ») efface les parts avec l'opération, comme voulu. Échange JSON (les parts n'y voyagent pas), archivage, export CSV, Prévisionnel, Notice, mode sombre de la fenêtre « Ventiler ». Rien poussé, rien installé.

## 21-11-2026 — Ventilation : les parts suivent un montant modifié

**Fait.** Commit sur `essai-ventilation`, rien sur `main`. `Database.update_tx` appelle `_ajuster_parts` dès que le montant change : tous les chemins y passent (fenêtre de modification, autre côté d'un virement, complétion d'une échéance à l'import). La première part prend la différence (100 = 70 + 30 corrigé à 110 donne 80 + 30) ; si elle changeait de signe ou tombait à zéro, toutes les parts sont ramenées en proportion, calcul en centimes, reste des arrondis à la plus grosse (25 donne 17,50 + 7,50) ; montant nul ou de l'autre signe : la ventilation est retirée. Les fenêtres de modification des Opérations, de la Recherche globale et des Catégories affichent « Ventilation ajustée » avec les parts changées (avant → après). Tests : 9 nouveaux (68 pour la ventilation), vus en échec d'abord ; suite complète 1 306 sur 1 306.
**Pourquoi.** Point le plus urgent de la ventilation : un montant corrigé laissait des parts dont la somme ne faisait plus le total, et les calculs par catégorie devenaient faux. La règle suit celle de la fenêtre « Ventiler », où la première part est toujours le reste.
**Puis.** À la demande de l'auteur, la case Catégorie d'une opération ventilée devient une étiquette : fond bleuté, texte bleu nuit en gras, même pointée (commit séparé, 1 test de plus ; suite complète 1 307 sur 1 307 ; aperçus clair et sombre vérifiés).
**Essai à l'écran.** Sur une nouvelle copie de la base, avec les tickets ventilés : montant modifié et étiquette, « c'est bon ». Copie mise à la Corbeille ; empreinte de la vraie base identique.
**Reste.** « Annuler » une suppression ne remet pas les parts ; échange JSON (les parts n'y voyagent pas), archivage, export CSV, Prévisionnel, Notice, mode sombre de la fenêtre « Ventiler ». Rien poussé, rien installé.

## 21-11-2026 — Ventilation : Recherche globale, parts dépliables, essai sur des tickets de caisse

**Fait.** Trois commits sur `essai-ventilation`, rien sur `main` :
(1) la Recherche globale montre « ✂ N catégories » et trouve une opération par la catégorie ou la sous-catégorie d'une de ses parts (`recherche.texte_cherche` les ajoute) ;
(2) un clic sur « ▸ ✂ N catégories » montre les parts en lignes juste sous l'opération (« ▾ »), un second clic les cache, dans l'onglet Opérations et dans la Recherche globale (fonction commune `clic_deplie`). Les lignes des parts reprennent les valeurs de tri de l'opération : le tri de Qt, stable, les garde collées dessous quelle que soit la colonne. Elles ne se pointent pas et ne comptent qu'une fois dans la sélection, l'export CSV et l'impression ;
(3) police bleu nuit et fond ivoire pour les parts.
Tests : 12 nouveaux (59 pour la ventilation), chacun vu en échec d'abord ; suite complète 1 297 sur 1 297.
**Essai sur données réelles.** Un outil privé, hors du dépôt, lit des tickets de caisse PDF et propose une ventilation par article (catégorie selon le taux de TVA et des mots-clés). Appliquée à une **copie** de la base de l'auteur, avec le code de la branche : 39 opérations ventilées, aucune refusée. L'auteur l'a parcourue à l'écran, a demandé la Recherche, le dépliage et la couleur, puis « c'est bon ». Copie mise à la Corbeille ; empreinte de la vraie base identique avant et après.
**Pourquoi.** Voir la ventilation sur un vrai volume avant de la reporter sur `main` (début janvier 2027).
**Reste.** Montant modifié d'une opération ventilée (le plus urgent), « Annuler » une suppression, échange JSON, archivage, export CSV (les parts n'y sont pas détaillées), Prévisionnel, Notice, mode sombre de la fenêtre « Ventiler ». Rien poussé, rien installé.

## 21-11-2026 — Ventilation : la branche d'essai suit main (prénom retiré)

**Fait.** Point sur la branche `essai-ventilation` (dossier `Pecule-ventilation`) : ses 5 étapes faites, 47 tests de la ventilation au vert. Elle était partie d'un `main` antérieur au retrait du prénom de l'auteur : 19 lignes le portaient encore. `main` fusionné dans la branche, sans conflit ; les deux lignes écrites pour la ventilation dans `tests/test_ventilation.py` corrigées à la main. Plus aucune ligne avec le prénom, ni dans la branche ni dans `main`. Suite complète de la branche : 1 285 tests sur 1 285.
**Pourquoi.** Au report de la ventilation sur `main` en janvier, ces lignes y seraient revenues et le contrôle de publication les aurait refusées.
**Reste.** Inchangé : montant modifié d'une opération ventilée (le plus urgent), « Annuler » une suppression, échange JSON, archivage, export CSV, Prévisionnel, Recherche, Notice, mode sombre de la fenêtre « Ventiler ». Rien poussé, rien installé.

## 20-11-2026 — Prénom de l'auteur retiré avant la sortie du 01-12

**Fait.** Le contrôle de livraison refuse désormais le prénom de l'auteur. (1) Dix-huit commentaires de code et de tests disent « choix de l'auteur », « Chez l'auteur »… ; l'identifiant Windows `andre.Pecule.1.0` de la barre des tâches ne change pas (le changer décrocherait l'icône épinglée) et devient une exception de la liste privée. (2) Le journal et son archive : 138 lignes, seul ce mot change. (3) Les dix messages de commit pas encore publiés (« 1.42.x déployée chez … ») réécrits en « chez l'auteur », sur `main` et les trois branches d'essai en une seule passe, après sauvegarde (quatre branches `sauvegarde-…-20-11-2026` et un fichier `pecule-avant-reecriture-20-11-2026.bundle` de 24,4 Mo, vérifié). Preuves : code des quatre branches identique au bit près, exactement ces dix lignes changées dans les messages, branches d'essai toujours rattachées à `main` (5, 8 et 0 commits propres, comme avant), modifications en cours de `Pecule-multilangue` intactes. (4) Les cinq messages déjà publics depuis le 01-11 restent tels quels (pas de push forcé). Contrôle avant livraison : 1 238 tests sur 1 238, confidentialité sans rien de suspect (217 fichiers, messages et auteurs des commits compris), ruff propre.
**Pourquoi.** Pas de prénom dans le dépôt public ; sans cela, le contrôle de publication du 01-12 aurait bloqué. Le code gelé depuis le 14-11 ne change pas de fonctionnement : seuls des commentaires et des messages bougent.
**Attention.** Les identifiants des commits locaux ont changé : ceux cités dans les entrées précédentes de ce journal ne se retrouvent plus que dans les branches de sauvegarde.
**Reste.** Les cinq messages publics seront signalés à chaque `--publication` : à ignorer en connaissance de cause. Après la sortie du 01-12, branches et fichier de sauvegarde pourront partir à la Corbeille, avec l'accord de l'auteur.

## 20-11-2026 — Ventilation d'une opération : premières étapes sur la branche d'essai

**Fait.** Branche `essai-ventilation` (dossier `F:\Projets\Pecule\Pecule-ventilation`), cinq commits, rien sur `main` :
(1) table `parts_operation` ajoutée aux bases existantes sans toucher aux opérations ; l'opération « mère » garde montant, date et pointage ; somme des parts contrôlée au centime, au moins deux parts, jamais « Transaction exclue » ; pas de suppression en cascade (le bouton « Annuler » réécrit l'opération par INSERT OR REPLACE), les parts partent explicitement dans `delete_tx` ;
(2) calculs par catégorie : `Database.deplier` remplace chaque opération ventilée par ses parts (même total) pour le Budget, les Catégories, le rapport mensuel et les calculs par catégorie du Bilan ; solde, mouvement et nombre d'opérations restent sur les opérations entières ;
(3) fenêtre « Ventiler l'opération » (clic droit dans la liste des Opérations) : la première part se calcule toute seule (le reste du montant), « Enregistrer » grisé tant qu'il manque une catégorie ou que les parts dépassent, « Ne plus ventiler » après confirmation ;
(4) liste des Opérations : « ✂ 2 catégories » (sans pastille), détail des parts au survol, filtre par catégorie qui trouve les parts ;
(5) traitements en masse : les renommages (Recatégoriser, sous-catégories, nettoyage des noms) suivent les parts via `changer_classement` ; règles automatiques, nouvelle règle sur l'historique, Harmoniser et « Changer la catégorie » laissent les opérations ventilées de côté et le disent.
Tests : 47 nouveaux, chacun vu en échec d'abord ; suite complète 1 285 sur 1 285. Fenêtre et liste vérifiées en image (thème clair, 1 280 px).
**Pourquoi.** Idée rouverte le 20-11 (plusieurs utilisateurs la demandent), prévue pour la mise à jour de début janvier 2027 ; modèle A choisi (table séparée), qui garde l'import et les doublons intacts. La version du 01-12 n'est pas touchée.
**Incidents.** Un BOM ajouté par PowerShell en tête de `ui/models.py` a fait échouer 17 tests qui relisent le code : retiré. La branche avait d'abord été ouverte dans `Comptes-Budget` lui-même ; remis sur `main`, la branche a désormais son dossier comme les autres essais.
**Essai à l'écran.** La version de la branche a été ouverte pour l'auteur sur une **copie** de sa base (copiée en lecture seule dans un dossier temporaire, programme lancé avec ce dossier comme dossier des données). Il l'a essayée puis a dit « c'est bon ». Fenêtre fermée, copie et sa sauvegarde automatique mises à la Corbeille ; empreinte de la vraie base identique avant et après, sans table des parts.
**Reste.** Montant d'une opération ventilée modifié (les parts ne suivent pas) ; « Annuler » une suppression ne remet pas les parts ; échange JSON, archivage, export CSV, Prévisionnel, Recherche ; Notice ; mode sombre de la fenêtre « Ventiler » à voir.

## 19-11-2026 — Version Linux rétablie sur le site et le README

**Fait.** Annulation du commit `aa74254` (retrait de Linux du 14-11) : bouton et section Linux du README, bouton « Télécharger pour Linux » et mentions du site, test `test_linux.py`. Le numéro du site (1.42.22) est gardé. 1 238 tests sur 1 238.
**Pourquoi.** L'auteur annule le report : Windows et Linux sortent le même jour, le 01-12-2026.
**Décision.** La version Linux est **publiée depuis PC-LINUX** le 01-12-2026 (AppImage construite et jointe à la release là-bas, nom fixe, avec son SHA-256) ; ce PC-ci publie le code, le site et la release Windows. Les corrections passent d'un poste à l'autre par compte rendu, le code ne s'envoie plus (consigne `Pecule-Linux` réécrite).
**Envoi.** La nouvelle consigne `CONSIGNE-pour-Claude-PC-LINUX.md` (5,5 Ko) a été envoyée à PC-LINUX par LocalSend : « Terminé » affiché côté pc-bureau ; réception sur PC-LINUX confirmée par l'auteur. Attendu en retour : la réponse à la première étape (version affichée, état du code, ce qu'il faut pour publier).
**Reste.** Rien n'est poussé. À régler : l'accès GitHub de PC-LINUX (avec l'accord de l'auteur) et l'ordre des deux publications (qui crée la release, qui joint l'AppImage). Les liens vers `Pecule-x86_64.AppImage` ne marcheront qu'une fois la release publiée avec ce fichier joint : ne pousser le site qu'avec elle. Contrôle avant livraison (`--publication`) à lancer avant la sortie.

## 19-11-2026 — Trois corrections de la version Linux reportées sur Windows

**Fait.** Reportées depuis la 1.0.2 Linux : (1) Solde à date égale — le tableau départage les opérations de même date comme le calcul du Solde (date, autre date, identifiant), `ui/models.py` ; (2) fenêtre « Mise à jour » : `adjustSize()` après le message vert, la fin du texte n'est plus coupée ; (3) test du menu : comparaison avec et sans les petits boutons du pied, au lieu d'une limite fixe de 654 px qui dépendait des polices. Deux tests écrits d'abord, vus en échec, puis corrections. Suite complète : 1 238 tests sur 1 238.
**Pourquoi.** Bugs relevés à l'écran sous Linux, qui valent aussi pour Windows. Ne sont pas reportés : la numérotation Linux et le lien « versions Linux » du bouton « Mise à jour ».
**Numéro.** 1.42.29 (dernier chiffre : correctifs sans nouvelle fonction), `constants.py` et `Lisez-moi.txt`. Notice relue : rien à changer. Contrôle avant livraison : 1 238 tests sur 1 238, ruff propre, seuls les « À VOIR » habituels (boîte « Échéances du mois » du pilote).
**Déploiement.** Exe 1.42.29 installé chez l'auteur (Pécule fermé, ancien exe gardé en `Pecule.exe.avant-1.42.29`, `Lisez-moi.txt` copié) ; `_internal` copié par robocopy (code 1) ; empreinte de `comptes.db` identique avant et après ; exe installé identique à celui construit.
**Ménage.** L'ancienne réserve `Pecule.exe.avant-1.42.28` (1.42.27) mise à la Corbeille, avec l'accord de l'auteur ; seule `avant-1.42.29` reste.
**Pour Linux.** Compte rendu `COMPTE-RENDU-WINDOWS-1.42.29-pour-PC-LINUX.md` (dans `Pecule-Linux`) envoyé par LocalSend, reçu sur PC-LINUX.
**Reste.** Rien n'est poussé.

## 19-11-2026 — Tout Pécule regroupé dans F:\Projets\Pecule

**Fait.** Le code (`Comptes-Budget`), la branche d'essai `Pecule-multilangue`, `Pecule-Linux`, les deux anciens audits et `instagram-pecule` déplacés dans `F:\Projets\Pecule`. Branches d'essai rattachées par `git worktree repair` ; `git fsck` sans erreur, `main` propre. 45 chemins corrigés dans 21 fichiers vivants (contrôle avant livraison, pilote d'écran, routine d'import, réglages de Claude Code, charte, mémoire) ; les journaux et les anciens audits gardent l'ancien chemin. Suite complète : 1 236 tests sur 1 236 à la nouvelle place ; contrôle avant livraison lancé sur `F:\Projets\Pecule\Comptes-Budget` : tout OK sauf les deux « À VOIR » habituels (numéro déjà installé, boîte « Échéances du mois » du pilote).
**Pourquoi.** Demande de l'auteur : voir d'un coup d'œil tout ce qui touche à Pécule. L'installation et la vraie base (`F:\budget-app\Pecule`) ne bougent pas.
**Puis.** `Pecule-clic-categorie` déplacé à son tour, après l'archivage de la séance qui le tenait ouvert (accord de l'auteur) : 277 fichiers des deux côtés, rattaché, branche `essai-clic-categorie` propre. L'ancien dossier `F:\Projets\Comptes-Budget`, resté vide, est à la Corbeille.
**Reste.** Ouvrir les prochaines séances dans le nouveau dossier.

## 19-11-2026 — Dossier Linux déplacé dans F:\Projets

**Fait.** Dossier `Pecule-Linux` déplacé du Bureau vers `F:\Projets\Pecule-Linux` (copie, empreintes SHA-256 des deux fichiers identiques, puis original à la Corbeille). Contenu : consigne et `Pecule-sources-1.42.28.zip`.
**Pourquoi.** Demande de l'auteur : le ranger avec les projets. C'est désormais sa place fixe.
**Reste.** Rien.

## 19-11-2026 — Dossier 1.42.28 pour la machine Linux ; portrait de l'auteur embarqué sous Linux

**Fait.** En préparant le dossier, constaté que `outils/construire_linux.sh` n'embarquait pas `auteur.png`, ajouté au script Windows en 1.42.24 : l'AppImage aurait eu une fenêtre « À propos de l'auteur » sans portrait. Test d'abord (`test_linux_embarque_les_memes_fichiers_que_windows`, en échec avant : tout fichier `--add-data` de `Construire-Exe.bat` doit l'être aussi par le script Linux et recopié à côté du programme), puis correction. 1 236 tests sur 1 236. Archive du code 1.42.28 (sans aucune donnée, scripts en LF) et nouvelle consigne dans le dossier fixe `Pecule-Linux` du Bureau (zip et consigne 1.42.18 à la Corbeille).
**Pourquoi.** Demande de l'auteur : mettre à jour le dossier Linux. La version Linux n'est plus publiée le 01-12 (report du 14-11) ; la machine Linux la garde pour l'usage et les essais.
**Reste.** Transfert par LocalSend, construction et essai sur la machine Linux, compte rendu à rapporter.

## 19-11-2026 — Comparatif, pistes d'évolution et essai du clic droit sur une catégorie

**Fait.** Comparaison de Pécule avec deux autres logiciels de comptes, puis deux idées notées pour après la sortie du 01-12 : pièces jointes aux opérations et objectifs d'épargne. Note de conception de l'import d'un classeur .xlsx (convertisseur réutilisant l'import CSV), non décidée. Constat : le Bilan a déjà barres sur 12 mois, camembert et courbe du solde. Essai sur une branche à part (`essai-clic-categorie`, dossier séparé, commit local, rien poussé) : un clic droit sur une ligne de « Dépenses par catégorie » du Bilan ouvre une fenêtre en lecture seule avec les mouvements de la catégorie sur la période (4 tests écrits d'abord, suite complète à 1 240 verts). Même jour, sur demande de l'auteur : le clic droit ouvre directement la fenêtre, sans petit menu intermédiaire (5 tests, suite complète à 1 241 verts). Puis le même clic droit sur une ligne « N fois » de « Plus grosses dépenses » ouvre le détail des opérations regroupées (8 tests, suite complète à 1 244 verts). Puis le même clic droit sur « Sources de revenus » (9 tests, suite complète à 1 245 verts). Puis clic droit sur le bandeau « Encours carte bancaire » : détail des opérations carte annoncées et en cours (suite complète à 1 247 verts). Essai à la main sur une copie des données réelles : totaux égaux aux lignes, colonne « État » élargie. Puis le chiffre en gras de cette fenêtre devient le prochain prélèvement ; le total avec les échéances suivantes (paiements en plusieurs fois) passe en petit, parce qu'il prêtait à confusion (suite complète à 1 248 verts). Enfin, dans le titre du bandeau, le montant prévu au prochain prélèvement est écrit en grand, seul sur sa ligne : c'est le vrai chiffre à débiter (suite complète à 1 249 verts). Le bout droit du bandeau ne montre plus que les paiements en plusieurs fois, et rien s'il n'y en a pas ; la phrase du reste en fin de mois passe au survol (suite complète à 1 251 verts).
**Pourquoi.** Savoir ce que Pécule a de plus et de moins ; voir d'un clic ce qu'il y a derrière un chiffre du Bilan, et que le bandeau carte mette en avant le vrai montant à prélever. `main` et la sortie du 01-12 restent intacts (code gelé, tout est sur la branche d'essai). Piège noté : lancé depuis le code, Pécule n'ouvre pas la base de l'installation ; l'essai s'est fait sur une copie, l'original intact. Essai validé par l'auteur ; la copie et la sauvegarde automatique créée à côté au lancement (même empreinte que l'original) sont parties à la Corbeille.
**Reste.** Fusion de la branche `essai-clic-categorie` dans `main` à décider après le 01-12. Le réglage « plafond d'encours carte », inutilisé depuis la 1.30.0, sera effacé de la base de l'auteur après le 01-12 (sauvegarde avant). Rien d'autre n'est décidé : arbitrer pièces jointes, objectifs d'épargne et import .xlsx (dépendance `openpyxl` ou lecture directe du zip) après la sortie. Note : `livrables\pecule-conception-import-excel-et-graphiques-19-11-2026.md`.


## 19-11-2026 — Comparaison de Pécule avec deux logiciels

**Fait.** Rapport sourcé comparant l’état local de Pécule avec Radinus et Comptes & Budget d’AlauxSoft; distinction entre versions, avantages propres, écarts et améliorations classées.
**Pourquoi.** Identifier les points différenciants de Pécule et prioriser la fiabilité des imports avant la parité fonctionnelle.
**Reste.** Aucun code modifié. Radinus est installé pour comparaison seulement; Comptes & Budget a été utilisé avant Pécule. Les pistes proposées restent à arbitrer.

## 18-11-2026 — Notice : la ligne « À propos » dit le département (1.42.28)

**Fait.** Correction de texte dans la notice : la ligne « À propos » du tableau du menu dit aussi que la fenêtre de l'auteur montre le département (en plus du portrait et du pseudo public). Un test garde ce libellé. Suite complète : 1 235 tests passés, code de sortie 0 ; contrôle de livraison sans blocage, la ligne modifiée et son test relus à la main. Vérifié sur une copie d'essai : titre « Pécule — v1.42.28 », ligne lue dans la notice par UIAutomation.
**Pourquoi.** Le texte de la notice ne décrivait pas tout ce que la fenêtre de l'auteur affiche.
**Déployé chez l'auteur le 18-11** (1.42.28) : base identique (même SHA-256 avant et après), réserve `avant-1.42.28` seule (1.42.27 à la Corbeille de F:). Commit local `8102076`, rien poussé.
**Reste.** Le pilote à l'écran signale la boîte « Échéances du mois » au démarrage : déjà notée le 18-11, elle ne vient pas de ce changement (à confirmer). Notice et Lisez-moi à relire avant la sortie du 01-12.

## 18-11-2026 — Bouton « Page du projet » dans « À propos » (1.42.27)

**Fait.** La fenêtre « À propos de Pécule » n'écrit plus le lien du dépôt : une ligne de trois boutons (« À propos de l'auteur », « 🌐 Page du projet sur GitHub », « Fermer »), comme dans Recharges VE. La notice décrit la place du bouton « À propos » (à côté de « Quitter ») et le Lisez-moi porte la version 1.42.27. Suite complète : 1 234 tests passés, code de sortie 0 ; contrôle de livraison sans blocage. Vérifié sur une copie d'essai : titre, les trois boutons, portrait et lieu de l'auteur.
**Pourquoi.** Présentation identique à Recharges VE ; l'adresse n'est plus écrite en clair dans la fenêtre.
**Déployé chez l'auteur le 18-11** (1.42.27) : base identique (même SHA-256 avant et après), réserve `avant-1.42.27`, réserve 1.42.26 à la Corbeille. Rien poussé.
**Reste.** Le pilote à l'écran signale une boîte « Échéances du mois » au démarrage (déjà notée le 18-11) : cette modification ne touche pas à ce code, à confirmer. La décision sur `auteur.png` avant la sortie publique reste ouverte.

## 18-11-2026 — Icône, portrait et libellé « À propos » corrigés (1.42.26)

**Fait.** Le fichier livré avec l'appli (icône, portrait de l'auteur) est cherché à côté du programme, sinon dans ses données internes (fonction `fichier_livre`) : dans l'exe, l'icône et le portrait manquaient. Le bouton du pied du menu s'appelle « À propos » sans émoji, pour tenir dans la largeur du menu. La fenêtre de l'auteur affiche aussi le lieu. La notice et deux tests sont adaptés ; le Lisez-moi dit désormais que le bouton, et non le numéro, ouvre la fenêtre. Suite complète : 1 233 tests passés, contrôle de livraison vert. Vérifié sur une copie d'essai : titre, bouton lisible en entier, icône, portrait, lieu.
**Pourquoi.** Défauts vus sur la copie d'essai de la 1.42.25 : icône et portrait absents de l'exe, libellé coupé.
**Déployé chez l'auteur le 18-11** (1.42.26) : base identique (même SHA-256 avant et après), réserve `avant-1.42.26`, réserve 1.42.25 à la Corbeille. Rien poussé.
**Reste.** Le pilote à l'écran a vu une boîte « Échéances du mois » au démarrage, à regarder (elle ne vient pas de ce changement, à confirmer). `auteur.png` est toujours commité en local, non poussé : décision avant la sortie publique. Le test de l'icône a été écrit après le défaut, sans être vu échouer avant la correction.

## 18-11-2026 — Bouton « À propos » dans le pied du menu (1.42.25)

**Fait.** Le numéro de version n'est plus cliquable : un bouton « ℹ️ À propos » est dans le pied du menu, à côté de « Quitter ». Il ouvre la fenêtre « À propos de Pécule ». Nouveau portrait dans « À propos de l'auteur » (`auteur.png`, réduit à 220 × 330). La notice, le tableau des outils du menu de gauche, est mise à jour ; deux tests adaptés. Suite complète : 1 232 tests passés, code de sortie 0.
**Pourquoi.** Demande de l'auteur : un bouton se voit mieux qu'un numéro cliquable.
**Déployé chez l'auteur le 18-11** (1.42.25) : base inchangée (même SHA-256 avant et après), ancien programme gardé en réserve, réserve précédente à la Corbeille. Vérifié sur une copie d'essai : titre, bouton, portrait.
**Reste.** Dans le pied du menu, à 1280 px de large, le libellé « ℹ️ À propos » est coupé en « À prop » : à corriger. `auteur.png` est commité en local, non poussé : à décider avant toute sortie publique.

## 18-11-2026 — Fenêtre « À propos de l'auteur » (1.42.24)

**Fait.** Le bouton « À propos de l'auteur », dans « À propos de Pécule », ouvre une fenêtre avec un portrait, le pseudo public et le département de l'auteur, et le copyright. Constantes `AUTEUR_PSEUDO` et `AUTEUR_LIEU`, image `auteur.png` embarquée dans l'exe par `Construire-Exe.bat`, cherchée à côté de l'exe. La notice décrit ce bouton. Suite complète : 1 232 tests passés, code de sortie 0.
**Pourquoi.** Demande de l'auteur : retrouver l'auteur dans l'appli, avec une image.
**Déployé chez l'auteur le 18-11** (1.42.24) : base inchangée (même SHA-256 avant et après), version précédente gardée en réserve, la réserve d'avant à la Corbeille. Portrait contrôlé à l'écran dans une copie d'essai. Rien poussé.
**Reste.** Décider si le portrait entre dans le dépôt public : il n'y est pas encore commité.

## 18-11-2026 — Fenêtre « À propos de Pécule »

**Fait.** Un clic sur le numéro de version, en bas du menu de gauche, ouvre « À propos de Pécule » : logo, version, « écrit en Python, bâti avec PySide6 », copyright, « sans aucune garantie », licence MIT et lien vers le dépôt. Le texte du numéro ne change pas, donc le menu ne grandit pas ; l'infobulle de ce numéro reçoit sa propre règle de couleurs (sinon elle héritait du gris). Nouveau module `ui/a_propos.py`, constantes `DEPOT_URL` et `COPYRIGHT_TITULAIRE`, 5 tests (`test_a_propos.py`, dont l'un compare le titulaire au fichier LICENSE). 1 229 tests passés.
**Pourquoi.** Idée de l'auteur en voyant la fenêtre d'une autre appli libre : un utilisateur doit pouvoir trouver l'auteur, la licence et le dépôt dans l'appli. Le copyright reprend le pseudo déjà publié dans LICENSE, jamais le nom civil.
**Déployé le 18-11 : 1.42.23** (exe construit, titre « Pécule — v1.42.23 » vérifié sur une copie d'essai, base de l'auteur identique avant/après : même empreinte SHA-256 ; 1 229 tests, contrôle de livraison vert ; ligne ajoutée au Lisez-moi et à la notice). Réserve : `Pecule.exe.avant-1.42.23` seule (`avant-1.42.22` mise à la Corbeille sur sa demande). Rien poussé.
**Reste.** Même fenêtre à reprendre dans le Photovoltaïque et Recharges VE si l'auteur le confirme.

## 18-11-2026 — Préparation de la sortie du 01-12 (1.42.22)

**Fait.** Captures de la vitrine refaites (données inventées, avec la colonne Solde), notes de version renommées en `notes-version-1.42.22.md` avec le Solde et le correctif LCL, README et `softwareVersion` du site à 1.42.22. Contrôle `--publication` : vert sauf le manifeste Scoop ; 1 224 tests sur 1 224. Rien poussé.
**Pourquoi.** L'auteur a levé le gel du 14-11 pour le Solde des Opérations et le correctif LCL : la sortie publiera la 1.42.22, déjà essayée chez lui.
**Reste.** Notes relues et validées par l'auteur le 18-11 ; le jour J : archive, installeur, manifeste Scoop, Winget, push, release (plan : `F:\Projets\livrables\sortie-pecule-01-12-2026-etat-18-11.md`).

## 18-11-2026 — Opérations : compteur du haut réduit au nombre de lignes

**Fait.** Le compteur du haut ne dit plus que « 5 opérations » (avec « toute la période — » pour le filtre Non pointées). Son « mouvement » doublait le « Total » de la barre du bas ; la date utilisée et « ✔ pointées : … » sont passées dans la bulle d'aide du « Total ». Deux tests existants adaptés (le mot « mouvement » se lit désormais dans cette bulle), un test ajouté. 1 224 tests passés, ruff propre.
**Pourquoi.** Demande de l'auteur après avoir vu une capture avant/après.
**Déployé chez l'auteur le 18-11** (1.42.22) après son accord : ancien exe gardé en `Pecule.exe.avant-1.42.22` (la réserve `avant-1.42.21` mise à la Corbeille le 18-11 avec son accord), `comptes.db` inchangée (même SHA-256), rien poussé.
**Reste.** Rien d'ouvert sur ce point.

## 18-11-2026 — Opérations : le Solde dans l'impression et l'export CSV

**Fait.** La liste imprimée (aperçu, PDF) et l'export CSV des Opérations portent la colonne « Solde » en dernière place, vide pour une opération qui ne compte pas dans le solde. Elle n'apparaît que si les lignes ont un solde : la Recherche globale (qui partage l'impression) et les anciens CSV gardent leur forme. 2 tests ajoutés, 1 223 tests passés ; contrôle sur une base de démonstration (CSV et rendu).
**Pourquoi.** Reste laissé au point précédent, demandé par l'auteur après essai de la 1.42.20.
**Déployé chez l'auteur le 18-11** (1.42.21) après son accord : ancien exe gardé en `Pecule.exe.avant-1.42.21` (la réserve `avant-1.42.20` mise à la Corbeille le 18-11 avec son accord), `comptes.db` inchangée (même SHA-256), rien poussé.
**Reste.** Rien d'ouvert sur ce point. Le compteur « mouvement » du haut double encore le « Total » du bas.

## 18-11-2026 — Opérations : colonne Solde et récapitulatif du bas

**Fait.** Onglet Opérations : une colonne « Solde » (solde du compte après chaque opération, triable) et, sous le tableau, une barre Débit · Crédit · Total · Solde en banque · Solde final, sur le modèle de Radinus. Débit, Crédit et Total suivent les lignes affichées (période et filtres) ; les deux soldes sont ceux du compte entier. « Solde en banque » vient de `Database.soldes_compte`, donc identique au Bilan ; « Solde final » compte toutes les opérations (pointées ou non, à venir comprises). Les « Transaction exclue » et ce qui précède la date de départ n'entrent pas, comme au Bilan. Calcul dans `soldes_courants.py` (sans Qt) ; colonne ajoutée par `TxTableModel(avec_solde=True)`, Recherche et Catégories gardent leurs 9 colonnes. 4 tests ajoutés (valeurs inventées), 1 221 tests passés ; contrôle à la main sur une base de démonstration. Onglet Opérations : 970 px de large minimum, la moitié d'écran (1280 px) passe.
**Pourquoi.** Demande d'utilisateurs, reprise par l'auteur. Le solde par ligne est calculé sur tout le compte, pas sur les lignes filtrées : un filtre ne change pas le solde en face d'une opération.
**Déployé chez l'auteur le 18-11** après son accord : ancien exe gardé en `Pecule.exe.avant-1.42.20` (l'ancienne réserve `avant-1.42.19` mise à la Corbeille le 18-11 avec son accord), `comptes.db` inchangée (même SHA-256 avant et après), rien poussé.
**Exe de test.** Numéro 1.42.20 (commit `205bef8`) : notice et Lisez-moi complétés ; construit dans `dist\Pecule`, essai sur base séparée avant tout déploiement.
**Reste.** Pas déployé ni publié (code gelé sur la 1.42.19, sortie du 01-12 à décider). Impression et export CSV de la liste n'ont pas la colonne. Les soldes d'une même journée suivent l'ordre date d'opération puis identifiant : l'ordre exact de la banque n'est pas connu. À essayer sur les vraies données avant de livrer.

## 18-11-2026 — Relevé LCL : lignes de solde courtes acceptées

**Fait.** Un utilisateur de LCL (export « T_cpte_… », sans titres) ne pouvait pas importer son relevé de septembre-octobre. Cause : ses deux lignes de solde (première et dernière) n'ont que 4 colonnes (« date;solde;;compte »), alors que Pécule exigeait au moins 6 colonnes sur chaque ligne, donc refus de tout le fichier. Une ligne de solde est maintenant reconnue à sa forme (type vide, compte rempli, rien après) et écartée, qu'elle soit courte ou complétée de points-virgules. Deux tests ajoutés (valeurs inventées) : le premier échouait avant la correction ; le second garde le refus d'une ligne courte qui n'est pas un solde. Essai sur le vrai fichier en base jetable : 93 opérations, réimport sans doublon. 1 217 tests passés.
**Pourquoi.** L'utilisateur avait trouvé un contournement en supprimant la colonne du compte dans un tableur : le tableur complète alors toutes les lignes à la même largeur, ce qui masquait le défaut. La cause est l'appli, pas son fichier.
**Exe de test.** Numéro 1.42.19 (commit `7b4aad8`), construit dans `dist\Pecule`, correctif prouvé dans le PYZ ; l'auteur l'a essayé le 18-11 sur une base séparée : l'import du vrai fichier fonctionne. Déployé chez lui le 18-11 après son accord (ancien exe gardé en `Pecule.exe.avant-1.42.19`, `comptes.db` inchangée : même empreinte SHA-256 avant et après ; les réserves `avant-1.42.17` et `avant-1.42.18` mises à la Corbeille avec son accord), rien poussé.
**Reste.** Pas dans la version publique : entrera dans la sortie du 01-12 (code gelé sur la 1.42.18 : décision de l'auteur à prendre). L'utilisateur LCL a été prévenu par téléphone le 18-11 ; il n'aura le correctif qu'avec la sortie. Page « Mon relevé ne s'importe pas » : à compléter pour LCL.

## 18-11-2026 — Pécule en ligne dans la logithèque de PC Astuces

**Fait.** Le nouveau relevé d'exemple (sans marque UTF-8, en caractères simples) s'importe chez le testeur de PC Astuces, qui a mis la fiche en ligne le 18-11 : https://www.pcastuces.com/logitheque/pecule.htm. Fiche relue : version 1.41.28, application portable, Windows 10/11, import CSV/OFX/QIF et débit différé décrits correctement, aucune erreur trouvée.
**Pourquoi.** La cause de l'échec d'import était le transport du fichier par mail, pas l'appli (voir l'entrée du 17-11).
**Reste.** À la sortie du 01-12, prévenir PC Astuces pour que la fiche passe à la nouvelle version (remerciement envoyé par l'auteur le 18-11). Rien poussé.

## 17-11-2026 — Relevé d'exemple : cause de l'échec chez le testeur trouvée

**Fait.** Le testeur a renvoyé le fichier qu'il importait : même taille que l'original, seuls les trois premiers octets diffèrent. La marque UTF-8 (EF BB BF) a perdu son bit de poids fort en route et est devenue « o;? ». Ce « ; » ajoute une colonne en tête de l'en-tête, et l'import lit les libellés comme des dates (0 opération, reproduit). La marque est retirée de `docs/exemples/releve-exemple.csv` (fichier sans accent, donc en ASCII pur) et un test garde le fichier en ASCII. Il échoue sur l'ancien fichier et passe sur le nouveau.
**Pourquoi.** L'appli n'est pas en cause : le fichier a été abîmé pendant le transport du mail. Un fichier en ASCII pur traverse n'importe quelle messagerie.
**Reste.** Le nouveau fichier part au testeur dans un brouillon, envoyé par l'auteur lui-même. Rien poussé.

## 17-11-2026 — Réponse à PC Astuces : relevé d'exemple fictif

**Fait.** PC Astuces, qui veut tester Pécule pour sa logithèque et l'illustrer de captures, a demandé un relevé d'exemple. Aucun CSV n'existait dans le projet : un relevé fictif a été créé (60 opérations, août à octobre 2026, colonnes `Date;Libelle;Montant`, valeurs rondes inventées, libellés génériques), dans `F:\Projets\livrables\releve-exemple-pecule.csv`. Testé avec l'import de Pécule sur une base temporaire : 60 importées, 0 doublon, 0 illisible. Envoyé en pièce jointe par l'auteur. Le même fichier est ajouté au dépôt (`docs/exemples/releve-exemple.csv`) pour ceux qui veulent essayer Pécule sans leurs vrais comptes, avec un test d'import (`tests/test_releve_exemple.py`, 1 214 tests sur 1 214) et une phrase dans le README ; puis un paragraphe dans la partie « Installation » du site (essayer avec l'exemple, puis créer son vrai compte et supprimer celui de l'essai). La notice intégrée n'en parle pas : code gelé sur la 1.42.18, à reprendre après le 01-12. Le contrôle de livraison bloquait sur ce .csv : il admet désormais le seul dossier `docs/exemples/` (dont le contenu reste fouillé) ; contrôle relancé, plus aucun point bloquant, confidentialité sans rien de suspect.
**Pourquoi.** Un vrai relevé aurait donné des données personnelles à un tiers ; le fichier fictif suffit à des captures parlantes.
**Reste.** PC Astuces signale le soir même un import à zéro opération : le diagnostic a lu les libellés dans la colonne des dates. Non reproduit : la pièce jointe envoyée est identique au fichier (même empreinte) et s'importe en entier avec la 1.41.28 comme avec la 1.42.18. L'auteur l'a aussi vérifié avec l'installeur public 1.41.28 sur son PC : import normal. Hypothèse non prouvée : fichier réenregistré chez eux (Excel ?). Demande faite de réessayer sans l'ouvrir et, sinon, de renvoyer le fichier importé et le numéro de version. Si leur fichier montre un défaut de Pécule : test qui le reproduit, puis correction. Attendre ensuite leur retour (captures, parution dans la logithèque). Le fichier n'est pas dans le dépôt : à y ajouter seulement si on veut un exemple public.

## 14-11-2026 — Code gelé sur la 1.42.18

**Fait.** Gel du code avancé au 14-11 (il était prévu le 20-11) : la 1.42.18, installée chez l'auteur, est la version publiée le 01-12. Noté dans PROJET.md, la liste de sortie et la page des choses à faire.
**Pourquoi.** Décision de l'auteur, une fois les textes, les images et les notes de la sortie prêts.
**Reste.** D'ici le 01-12 : seulement la préparation (exe, ZIP, installeur, manifeste Scoop) et la publication, avec son accord le jour même. L'avertissement pour une opération pointée avant sa date attend la sortie.

## 14-11-2026 — Version Linux reportée : la sortie du 01-12 sera Windows seulement

**Fait.** Retirée des notes de version et de la ligne « Version publiée » du README (`8361e10`). Puis, du site et du README : la partie site/README des trois commits Linux du 06-11 (`36e0048`, `a476135`, `9c131ac`) est annulée, le numéro 1.42.18 gardé (`aa74254`). Plus de bouton « Télécharger pour Linux », de partie « Sous Linux » ni de « Windows et Linux » dans les titres ; vérifié dans le navigateur (aucun « Linux » ni lien `.AppImage` dans la page, un seul bouton de téléchargement, zone cohérente en largeur d'ordinateur). `test_un_seul_nom_pour_l_appimage` ne demande plus le lien : il vérifie que tout lien `.AppImage` qui reviendrait porte le bon nom. 1 213 tests sur 1 213. Contrôle : il ne manque que le manifeste Scoop (jour J).
**Pourquoi.** Décision de l'auteur : la version Linux n'est pas prête pour le 01-12 (jamais essayée sur un vrai bureau autre que la machine Linux de l'auteur, compte rendu de la 1.42.17 et de la 1.42.18 non revenu). Publiés sans le fichier, le bouton et les liens auraient mené à une page d'erreur.
**Reste.** Le code Linux (dossier des données, bouton Mise à jour, `APPIMAGE_URL`), les scripts de construction et la phrase « runs on Linux and macOS » du README (code lancé depuis Python, déjà publiée) restent. Pour remettre Linux : rejouer la partie site/README des trois commits. Notes de version (sans Linux) validées par l'auteur. Rien poussé.

## 14-11-2026 — Sortie du 01-12 : textes et images de la 1.42.18 prêts

**Fait.** État des lieux : installée 1.42.18, publique 1.41.28, 102 commits locaux. Premier contrôle `--publication` : numéro à 1.41.28 dans le README, le site et Scoop ; captures plus vieilles que 30 changements d'interface. Avec l'accord de l'auteur : ligne « Version publiée » du README (nouveautés depuis la 1.41.28) et `softwareVersion` du site à 1.42.18 ; `Lisez-moi.txt` réécrit « depuis la version publiée 1.41.28 » (retrait de ce qui était déjà publié, ajout du virement, de la taille du texte, des 1.42.2, 1.42.16 et 1.42.17), son test passe ; quatre captures refaites par `outils/captures_promo.py` (base inventée) et regardées une par une ; notes `notes-version-1.42.18.md` écrites d'après l'historique de `constants.py`. Contrôle relancé : 1 213 tests sur 1 213, confidentialité 210 fichiers, captures OK ; reste le manifeste Scoop (jour J) et la boîte « Échéances du mois » du pilote (connue).
**Pourquoi.** Gel du code le 20-11, sortie le 01-12 : préparer à l'avance les textes et les images.
**Reste.** Notes à relire par l'auteur. Une ligne sur Linux dans la notice. Compte rendu de la machine Linux (1.42.17 et 1.42.18) jamais revenu. Le Bilan de la capture montre un bandeau rouge « Budget dépassé » (octobre complet du jeu inventé). Si une 1.42.19 est installée avant le gel, refaire ces textes. Rien poussé.

## 19-11-2026 — Dossier Linux sous un nom fixe

**Fait.** Dossier du Bureau `Pecule-Linux-1.42.18` renommé `Pecule-Linux` ; contenu inchangé (`CONSIGNE-pour-Claude-PC-LINUX.md`, `Pecule-sources-1.42.18.zip`).
**Pourquoi.** Demande de l'auteur : ne plus changer le nom du dossier à chaque version. On remplacera désormais son contenu ; le zip garde son numéro.
**Reste.** Rien.

## 13-11-2026 — Dossier 1.42.18 pour la machine Linux

**Fait.** Nouveau dossier `Pecule-Linux-1.42.18` sur le Bureau : archive du code 1.42.18 (`git archive` de `87cace7`, 226 fichiers, aucune base, scripts `.sh` en LF, `APP_VERSION = "1.42.18"` et `tests/test_bouton_quitter.py` présents ; SHA-256 `3d0da5f6…e286`) ; 1 213 tests sur 1 213 sur la copie extraite, sous Windows. Consigne pour Claude sur PC-LINUX récrite : construire l'AppImage compatible, l'installer sous le nom fixe, regarder le bouton « Quitter » (emoji, menu sans défilement), essayer le bouton et Ctrl+Q, et rattraper le contrôle des contours sombres de la 1.42.17 s'il n'a pas été fait. Copie de la consigne dans `F:\Projets\livrables`.
**Pourquoi.** Demande de l'auteur : mettre le dossier Linux à jour après la 1.42.18.
**Puis.** Ancien dossier `Pecule-Linux-1.42.17` mis à la Corbeille avec l'accord de l'auteur.
**Reste.** Le compte rendu de la 1.42.17 n'est jamais revenu : la consigne demande de dire quelle version tourne là-bas. Retour attendu : `COMPTE-RENDU-LINUX-1.42.18.md`.

## 13-11-2026 — Petit bouton « Quitter » et Ctrl+Q (1.42.18, installée)

**Fait.** En bas du menu de gauche, sur la ligne du numéro de version, un petit bouton « 🚪 Quitter » ferme Pécule par `close()`, comme la croix (mêmes protections). Raccourci Ctrl+Q. Pour tenir sur un portable 1366 × 768, l'air au-dessus des titres de section passe de 6 à 5 px : menu mesuré à 687 px avec les vraies polices (687 avant aussi, 689 utiles). Notice et Lisez-moi complétés ; commit `68993ad`.
- Tests d'abord : `tests/test_bouton_quitter.py` (4 tests ; trois en échec avant, le quatrième garde la hauteur du menu). Deux tests du pied adaptés. Suite : 1 213 sur 1 213.
- Contrôle avant livraison : vert sauf ce journal et le rappel « Échéances du mois » du pilote. Exe construit sans le `.bat` ; copie d'essai : titre « v1.42.18 ». Installé : `Pecule.exe.avant-1.42.18` gardé, `_internal` recopié, empreinte de `comptes.db` identique avant et après.

**Pourquoi.** Demande d'un utilisateur : un bouton plus parlant que la croix. Un bouton de taille normale aurait fait défiler le menu sur un petit portable : l'auteur a choisi le petit bouton sur la ligne de la version.

**Reste.** Pas d'essai à l'écran sur la vraie base. Même bouton à prévoir dans Recharges VE (avant le 24-11) et le Photovoltaïque (après le 15-11), pour garder les trois applis pareilles. Réserve `Pecule.exe.avant-1.42.17` encore là.

## 11-11-2026 — Présentations des trois applis : demandes envoyées (Codex)

**Fait.** Pécule proposé à PC Astuces avec les deux autres logiciels : descriptions et liens des pages/vidéos préparés, envoi validé par l'utilisateur. Aucun retour trouvé dans Gmail à 11 h 12 après deux recherches couvrant aussi indésirables et corbeille. Relais détaillé : F:\Projets\livrables\PASSATION-CLAUDE-CODE-11-11-2026.md.
**Pourquoi.** Faire connaître les présentations déjà disponibles sans nouvelle publication de version.
**Reste.** Attendre PC Astuces, éviter de renvoyer la proposition ; reprendre le suivi sur demande. Aucun code, exécutable ou donnée d'usage modifié pendant cette démarche.

## 07-11-2026 — Dossier 1.42.17 pour la machine Linux

**Fait.** Nouveau dossier `Pecule-Linux-1.42.17` sur le Bureau : archive du code 1.42.17 (`git archive` de `b0da4c2`, 225 fichiers, aucune base, scripts `.sh` en LF, `_contour_de_champ` et le nouveau test présents ; SHA-256 `0bdfb43e…98ac`) et consigne pour Claude sur PC-LINUX. La consigne fait construire l'AppImage compatible, l'installer sous le nom fixe (en vérifiant d'abord que la consigne du nom fixe a bien été faite), et regarder les contours en mode sombre dans l'onglet Opérations et une fenêtre de saisie.
**Pourquoi.** Demande de l'auteur : mettre la 1.42.17 à jour pour la machine Linux.
**Puis.** Ancien dossier `Pecule-Linux-1.42.16` mis à la Corbeille avec l'accord de l'auteur.
**Reste.** Compte rendu Linux à recevoir.

## 07-11-2026 — Version 1.42.17 installée

**Fait.** Numéro monté (`APP_VERSION`, historique, `Lisez-moi.txt`), commit local `49f6bdf`. Contrôle avant livraison : 1 209 tests sur 1 209, numéro à ses 3 emplacements, confidentialité OK ; trois points à voir acceptés (code alors non commité, journal à écrire, boîte « Échéances du mois » des données d'essai). Exe construit sans le `.bat` ; `_contour_de_champ`, `drawComplexControl` et `PE_FrameLineEdit` prouvés dans le code embarqué. Essai sur une base inventée isolée : titre « v1.42.17 ». Installé (réserve `Pecule.exe.avant-1.42.17`), base identique avant et après (empreinte SHA-256), titre « Pécule — v1.42.17 — Compte courant » lu sur l'installation, fermée normalement.
**Pourquoi.** Demande de l'auteur après la correction du contour des champs en mode sombre ; nouveau numéro à chaque exe déployé.
**Puis.** Réserve `avant-1.42.16` mise à la Corbeille avec l'accord de l'auteur ; `avant-1.42.17` reste seule.
**Reste.** Le contour n'a pas été regardé à l'écran sur l'installation elle-même (seulement en image, base inventée). Rien publié.

## 07-11-2026 — Mode sombre : cases de saisie et listes déroulantes encadrées

**Fait.** En thème sombre, chaque case de saisie, liste déroulante et case de date ou de montant reçoit le contour des contrôles de la charte (`T["contour"]`, `#8A919C`), dessiné par `StyleClair` (`app.py`), trait d'un pixel sans lissage. Une case qui a le clavier garde le cadre bleu de Fusion. Test d'abord (`tests/test_contour_des_champs.py`, vu en échec dans les trois tailles de texte). 1 209 tests sur 1 209. Barre des filtres des Opérations regardée en image (base inventée vide, thème sombre) : chaque champ se détache.
**Pourquoi.** Signalé par l'auteur : dans la barre des filtres des Opérations, tout se confondait, on ne voyait pas où cliquer. Fusion leur dessinait un bord presque noir sur une page presque noire.
**Reste.** Le clair garde son dessin d'origine (bord plus pâle que la charte, non demandé). Pas d'exe construit ; pas regardé sous Linux ni dans les fenêtres de saisie.

## 06-11-2026 — Dossier 1.42.16 pour la machine Linux

**Fait.** Archive du code 1.42.16 (`git archive`, sans aucune donnée, scripts en fins de ligne LF) et consigne pour Claude sur la machine Linux, dans un dossier à part sur le Bureau. La consigne fait construire l'AppImage « compatible » (conteneur Ubuntu 22.04) et l'installer sur cette machine, pour l'essayer enfin sur un vrai écran ; elle demande l'empreinte de l'AppImage, la glibc demandée, et un regard sur les colonnes de la Recherche globale.
**Pourquoi.** Demande de l'auteur : construire l'AppImage de la 1.42.16 sur la machine Linux. Pas de base jointe : la 1.42.16 ne change pas la structure, et l'auteur saisit des deux côtés.
**Puis.** Ancien dossier 1.42.15 (avec la copie de la base) mis à la Corbeille avec l'accord de l'auteur. Compte rendu de la machine Linux reçu : AppImage compatible construite dans Ubuntu 22.04, 1 206 tests sur 1 206, glibc 2.35 au plus, SHA-256 `e5464872…a97d` (67 Mo), lancée sans écran dans Ubuntu 22.04, Debian 12 et Fedora 40 ; installée et essayée **pour la première fois sur un vrai bureau** : titre « v1.42.16 », base intacte (même empreinte, 6 365 lignes), Recherche globale corrigée (Libellé lisible, Crédit visible, « … » et survol sur la sous-catégorie), Dupliquer et correcteur OK, emoji et thème sombre bien affichés. Le « Libellé coupé sans … » signalé n'est pas un défaut : ce libellé fait 32 caractères dans la base, la banque l'a coupé elle-même (limite du champ NAME de l'OFX) ; l'import de Pécule ne coupe rien.
**Décidé.** L'auteur accepte la suggestion de la machine Linux : l'AppImage s'y installe sous le nom fixe `Pecule-x86_64.AppImage`, le raccourci ne change plus ; consigne de renommage préparée sur le Bureau.
**Reste.** Fermeture lente constatée une fois (il a fallu fermer deux fois) : à surveiller. Toujours pas d'essai sur un vrai bureau Debian, Fedora ou Mint.

## 06-11-2026 — Version 1.42.16 installée

**Fait.** Numéro monté (`APP_VERSION`, historique, `Lisez-moi.txt`), contrôle avant livraison (deux points à voir acceptés : journal à écrire, boîte « Échéances du mois » des données d'essai ; notice relue, juste depuis la 1.42.15). Exe construit sans le `.bat` ; `ajuster_colonnes_texte`, `PLAFONDS_PAR_COLONNE`, `type_enregistre`, « Nettoyer les catégories », `date_depart_par_defaut` (dialogs) et « 1.42.16 » prouvés dans le code embarqué. Essai sur une base inventée isolée : titre « v1.42.16 ». Installé (réserve `Pecule.exe.avant-1.42.16`), base identique avant et après (empreinte SHA-256), titre « Pécule — v1.42.16 — Compte courant » lu sur l'installation, fermée normalement. 1 206 tests sur 1 206.
**Pourquoi.** Nouveau numéro à chaque exe déployé chez l'auteur ; corrections d'avant le gel du 20-11.
**Puis.** Réserve `avant-1.42.15` mise à la Corbeille avec l'accord de l'auteur ; `avant-1.42.16` reste seule.
**Reste.** `Lisez-moi.txt` annonce encore « nouveautés depuis la version publiée 1.41.2 » : à revoir à la sortie. Rien publié.

## 06-11-2026 — Avant le gel du 20-11 : textes D1 à D3, types en double (A1), colonnes de texte plafonnées

**Fait.** Restes du contrôle des textes du 04-11, tests d'abord (5 tests vus en échec) : D1, la question du solde d'un nouveau compte dit l'année (« au 1er janvier 2026 ») ; D2, les outils de « Mettre au propre » prennent l'article (« Nettoyer les catégories »…), notice comprise ; D3, plus de capitales d'insistance (« il manque », « il a manqué », « virgules »), en minuscules plutôt qu'en gras, le bandeau de la carte n'affichant que du texte simple. A1 : l'import écrit les types comme les autres banques (« Cheque », via `type_enregistre`), et le filtre Type regroupe par type affiché, ce qui répare aussi les bases déjà touchées. Colonnes Catégorie, Sous-catégorie et Type plafonnées (30, 24 et 24 caractères moyens), texte entier au survol, dans les trois tableaux d'opérations : dans la Recherche globale à 1 000 px, sous Windows, le Libellé passe de 53 à 150 px et la Sous-catégorie de 241 à 144 px (3 tests). 1 206 tests sur 1 206.
**Pourquoi.** L'auteur a fixé le gel du code au 20-11 pour la sortie du 01-12 : seules des corrections petites et sûres passent avant. D4 (catégorie « Logement - maison ») est gardé tel quel : la renommer toucherait les données de tous les utilisateurs.
**Reste.** Pas d'exe construit. Le plafond n'a été regardé à l'écran que dans la Recherche globale (thème sombre, données inventées) ; l'onglet Opérations et le panneau des Catégories utilisent la même règle sans avoir été regardés. Non vu sous Linux.

## 06-11-2026 — Linux : compatible jusqu'à Ubuntu 22.04, et une écriture réservée à Python 3.12 corrigée

**Fait.** Report du compte rendu de la machine Linux de l'auteur. Une f-string de `ui/echeances_ouverture.py` réutilisait ses propres guillemets, écriture permise seulement depuis Python 3.12 : Pécule ne démarrait pas sous Python 3.10. Corrigé (texte affiché identique), avec un test qui fait relire tout le code par ruff aux règles de Python 3.9 (`tests/test_compat_python39.py`, en échec avant la correction). Site et README : la version Linux vise désormais Ubuntu 22.04, Linux Mint 21, Debian 12, Fedora 36 et plus récents ; le conseil `libfuse2` est retiré (l'AppImage n'en a plus besoin). En-tête de `outils/construire_linux.sh` corrigé : il construit pour la machine elle-même ; la version publique se construit dans un conteneur Ubuntu 22.04. 1 198 tests sur 1 198.
**Pourquoi.** Décision de l'auteur : une version Linux n'a d'intérêt que si elle se lance sur le plus de Linux possible. Construite sur un Linux de 2026, l'AppImage exigeait la glibc 2.43 ; construite dans Ubuntu 22.04, elle n'exige que la 2.35. Plus bas, Qt lui-même (PySide6 6.12) refuse de se lancer.
Ensuite, les deux scripts de la machine Linux sont rapatriés : `outils/construire_linux_compatible.sh` (nouveau, conteneur Podman Ubuntu 22.04 avec Python 3.12) et, fusionnée dans `construire_linux.sh`, la variable `PYTHON` qui choisit l'interpréteur et refait l'environnement s'il n'a pas la bonne version. Le README conseille Python 3.12 ou plus depuis les sources (PySide6 récent a planté sous 3.10 dans la Recherche globale). 1 198 tests sur 1 198.
**Reste.** Essais réels sur un bureau Debian, Fedora ou Mint (jusqu'ici, lancement sans écran dans des conteneurs). Recherche globale : colonne Libellé trop étroite sous Linux, à voir aussi sous Windows.

## 06-11-2026 — Version Linux proposée au téléchargement (sortie du 01-12)

**Fait.** Le site gagne un bouton « Télécharger pour Linux » et une partie « Sous Linux » (télécharger, rendre exécutable, `libfuse2`, Linux requis, données dans `~/.local/share/Pecule`, mise à jour) ; titre, description et JSON-LD disent « Windows et Linux ». Le README, en français et en anglais, propose l'AppImage. `outils/construire_linux.sh` se lance sur la machine Linux de l'auteur (plus dans WSL) et dépose aussi `dist-linux/Pecule-x86_64.AppImage`, le nom fixe du bouton Mise à jour ; un test vérifie que le bouton, le site, le README et le script donnent ce même nom. Rien n'est poussé.
**Pourquoi.** Décision de l'auteur : proposer Linux en plus de Windows, et construire sur sa machine Ubuntu 24.04. Conséquence acceptée et écrite sur le site : l'AppImage demande un Linux récent (glibc 2.38 : Ubuntu 24.04, Mint 22, Debian 13, Fedora 39 ou plus) ; Ubuntu 22.04, Mint 21 et Debian 12 ne sont pas pris en charge.
**Reste.** Construire et essayer l'AppImage de la sortie sur la machine Linux, la joindre à la release ; étendre le contrôle avant livraison à l'AppImage ; une ligne dans la notice intégrée. Non vérifié : une vraie Mint 22 ou Fedora, et la liste exacte des distributions (déduite de leur version de glibc).

## 06-11-2026 — Dossier Linux : la base de l'auteur jointe

**Fait.** Le dossier de mise à jour pour la machine Linux de l'auteur (code de la 1.42.15, déjà préparé le matin) reçoit en plus une copie de sa base, faite par l'API de sauvegarde de SQLite (application fermée), intégrité vérifiée et mêmes nombres de lignes dans les 7 tables. La consigne pour Claude sur cette machine dit maintenant de garder l'ancienne base en copie, puis de mettre la nouvelle à sa place, en contrôlant son empreinte et son intégrité.
**Pourquoi.** Demande de l'auteur : que les deux postes repartent des mêmes comptes plutôt que de tout ressaisir des deux côtés.
**Reste.** Transfert par LocalSend et mise à jour sur la machine Linux, puis compte rendu à rapporter. La copie de la base ne sort pas de ses deux postes.

## 06-11-2026 — Saisie passée à la banque un autre jour ; règles qui lisent les informations du relevé (1.42.15, installée)

**Fait.** Constaté par l'auteur après un import : (1) une échéance prévue le 4 et pointée à la main, prélevée par la banque le 5, est entrée en double — le filet « saisie manuelle » exigeait la même date, et le rapprochement à quelques jours ne visait que les échéances encore en attente ; (2) un remboursement de soins versé sous le même libellé qu'une rente est tombé dans la catégorie de la rente — seule la colonne « Informations complementaires » les distingue, et les règles ne la lisaient pas. Corrections : `trouver_saisie_decalee` rapproche une saisie à la main sans référence, hors carte, même montant au centime, 1 à 4 jours d'écart, seulement si une seule saisie et une seule ligne du relevé sont possibles ; la saisie reçoit date, référence et libellé d'origine de la banque, garde libellé et catégorie, et n'est jamais dépointée. `rules.texte_des_regles` ajoute le champ info au texte des règles ; l'aperçu de la fenêtre de saisie l'utilise (et ignore désormais les accents, comme la règle). Compte rendu : « opérations saisies d'avance rattachées ». Les tests du garde-fou des doublons portent désormais sur des achats carte (les saisies hors carte décalées ne doublent plus). Notice : limite réécrite, motif des règles. Tests d'abord (3 et 3 qui échouaient ; 13 tests nouveaux) ; 1 196 tests sur 1 196 ; essai : le relevé de l'auteur réimporté dans la copie d'avant import donne une seule ligne pour le prélèvement, complétée. Contrôle avant livraison vert (trois points à voir acceptés). Exe 1.42.15 : `trouver_saisie_decalee` et `texte_des_regles` prouvés dans le code embarqué. Installé (réserve `Pecule.exe.avant-1.42.15`), base identique, titre « v1.42.15 », vérifié à l'écran par la Recherche globale.
**Pourquoi.** Deux erreurs de l'import constatées sur les données de l'auteur ; leurs données ont été corrigées à part, avec son accord.
**Puis.** Réserves avant-1.42.13 et avant-1.42.14 mises à la Corbeille avec l'accord de l'auteur ; avant-1.42.15 reste seule.
**Reste.** Rien publié.

## 05-11-2026 — « Dupliquer… » au clic droit (1.42.14, installée)

**Fait.** Clic droit sur une seule opération de l'onglet Opérations : « 📋 Dupliquer… » ouvre « Nouvelle opération » remplie comme elle (date, montant, sens, libellé, type, catégorie, sous-catégorie, note). Le pointage, l'échéance prévue, le numéro de chèque et la référence bancaire ne sont pas recopiés, et rien n'est écrit sans « Enregistrer ». « Enregistrer et nouvelle » enchaîne ensuite sur des fenêtres vides. `TxDialog` reçoit un `modele` ; notice et Lisez-moi complétés ; commit `63ea6f7`.
- Tests d'abord : `tests/test_dupliquer.py` (4 tests, tous en échec avant). Suite : 1 183 sur 1 183. Contrôle avant livraison : vert sauf le journal (cette entrée) et le rappel « Échéances du mois » du pilote (ses données d'essai).
- Exe construit sans le `.bat` (avec `--collect-data spellchecker`) ; copie d'essai sur une base inventée : titre « v1.42.14 ». Installé : `Pecule.exe.avant-1.42.14` gardé, `_internal` recopié (robocopy code 1), empreinte de `comptes.db` identique avant et après.

**Pourquoi.** Demande d'un utilisateur : deux achats le même jour dans le même magasin. Copie non pointée : elle n'a pas encore été vérifiée sur le relevé.

**Reste.** Pas d'essai à l'écran par Claude sur la vraie base. Réserve `Pecule.exe.avant-1.42.13` encore là, à mettre à la Corbeille avec l'accord de l'auteur. Rien n'est publié.

## 05-11-2026 — Version 1.42.13 installée : français relu

**Fait.** Numéro 1.42.13 (`constants.py`, `Lisez-moi.txt` avec une ligne de nouveauté ; commit `5d29940`).
- Contrôle avant livraison : 1 179 tests sur 1 179, numéro à ses 3 emplacements, confidentialité (201 fichiers), traduction de Qt, Ruff. Trois points à voir acceptés : journal pas encore commité au moment du contrôle (commité ensuite, avant la construction), entrée 1.42.13 pas encore écrite, rappel « Échéances du mois » du pilote (ses données d'essai).
- Exe construit sans le `.bat` (avec `--collect-data spellchecker`). Preuve dans le code embarqué : « Toutes les deux semaines », « Plus grosses dépenses », « correspond à toutes », « archivée », « Cliquez sur une catégorie » présents ; « Bi-mensuelle », « top dépenses », « drill-down », « matche » absents.
- Copie d'essai sur une base inventée : titre « v1.42.13 », fermeture normale.
- Installé : ancien programme renommé `Pecule.exe.avant-1.42.13`, `_internal` recopié (robocopy code 1). Empreinte de `comptes.db` identique avant, après et après un lancement ; titre « Pécule — v1.42.13 — Compte courant » ; fermeture normale ; pas d'`erreurs.log`.

**Pourquoi.** Demande de l'auteur : voir les corrections de français dans l'appli. Rien n'est publié.
- Ménage, avec l'accord de l'auteur : `Pecule.exe.avant-1.42.12` mis à la Corbeille ; seule réserve gardée : `Pecule.exe.avant-1.42.13`.

**Reste.** Pas d'essai à l'écran par Claude.

## 05-11-2026 — Français : lot Pécule du contrôle du 26-10

**Fait.** Commit `345e171`, rien de poussé.
- Notice : « top dépenses » → « plus grosses dépenses » ; les trois listes du Bilan nommées comme à l'écran (l'ancien texte en citait une deux fois et oubliait « Dépenses par catégorie ») ; « drill-down » et « matche » remplacés ; « Cette tuile s'appelait… » ; la phrase du bouton « Ranger sous-catégories » a un sujet.
- Interface : « 1 déjà archivée » accordé au nombre ; « (3 opérations) » au lieu de « (3 op.) » ; fréquence « Toutes les deux semaines » au lieu de « Bi-mensuelle » (seul le libellé change, la valeur stockée reste `biweekly`) ; « Cliquez sur une catégorie ».
- README (partie française), texte alternatif du site, manifeste Scoop (« 100 % »).
- Déjà corrigés avant cette séance : « KPI », « l'app », « ex : », « ...0132 » dans la notice, le pluriel de la recherche, « par exemple 45,30 », Lisez-moi.txt accentué.
- Test `tests/test_francais_controle_26_10.py` (10 tests, tous en échec avant correction). Suite : 1 179 sur 1 179 ; Ruff (règle F) sans erreur.

**Pourquoi.** Étapes 3 à 5 du contrôle du français du 26-10-2026, lot de Pécule.
**Reste.**
- Pas encore dans un exe : visible chez l'auteur au prochain exe.
- Manifeste Winget : « Page de presentation » → « présentation » à la prochaine soumission (la 1.41.28 est déjà soumise).
- Espaces insécables du site (`&nbsp;` avant « : » sur certaines pages seulement) : attend la décision du point 0.
- Glossaire de la notice : l'entrée « Harmonisation » décrit l'outil « Suggérer catégories » (contenu, pas langue).
- Catégorie « Logement - maison » : laissée (nom stocké dans les bases).

## 05-11-2026 — Version 1.42.12 installée : le correcteur d'orthographe de la note

**Fait.** Numéro passé à 1.42.12 (`constants.py`, `Lisez-moi.txt` ; commit `6fd8939`).
- Notice : rubrique « Correcteur d'orthographe de la note », et `mots-perso.txt` signalé hors des sauvegardes et de l'export.
- Construction : `Construire-Exe.bat` et `outils/construire_linux.sh` emportent les dictionnaires (`--collect-data spellchecker`), gardé par un test ; le `.bat` installe `pyspellchecker` s'il manque.
- Contrôle avant livraison : 1 169 tests sur 1 169, numéro à ses trois emplacements, confidentialité (200 fichiers), traduction de Qt, Ruff. Deux points à voir acceptés : journal écrit après l'installation, et rappel « Échéances du mois » du pilote, dû à ses données d'essai.
- Exe construit sans le `.bat`. Preuve dans le code embarqué : `orthographe`, `case_note`, `dialogs` (`CaseNote`), `spellchecker` et le numéro. Les 12 dictionnaires sont dans `_internal\spellchecker\resources` (7,3 Mo, dont 0,5 pour le français) ; dossier de 138 Mo.
- `pyspellchecker` lit son dictionnaire par `pkgutil.get_data`. Une sonde construite avec le même PyInstaller le charge (139 905 mots, « remboursemnt » corrigé).
- Copie d'essai lancée sur une base inventée : titre « v1.42.12 ». L'essai à l'écran n'a pas été fait (accès refusé par l'auteur).
- Installé : ancien programme renommé `Pecule.exe.avant-1.42.12`, `_internal` recopié (robocopy code 3 : copiés + anciens retirés). Empreinte de `comptes.db` identique avant, après et après un lancement ; titre « Pécule — v1.42.12 — Compte courant » ; fermeture normale ; pas d'`erreurs.log`.
- Essai par l'auteur dans la fenêtre de l'appli installée : le correcteur fonctionne.
- Ménage, avec son accord : `Pecule.exe.avant-1.42.11` mis à la Corbeille ; seule réserve gardée : `Pecule.exe.avant-1.42.12`.

**Pourquoi.** Demande de l'auteur : voir le correcteur dans l'appli. Rien n'est publié.
**Reste.**
- Emporter le seul dictionnaire français (gain d'environ 6,8 Mo).
- Décider si `mots-perso.txt` va dans les sauvegardes et l'export.
- README à la prochaine sortie.

## 05-11-2026 — Correcteur d'orthographe : la case Note des fenêtres

**Fait.** Nouvelle case `ui/case_note.py` (`CaseNote`) à la place du `QLineEdit` de la Note, dans les fenêtres Opération et Virement. C'est une case de texte réglée sur une seule ligne. Elle répond aux mêmes commandes (`text`, `setText`, `setMaxLength`) : la protection des saisies non enregistrées n'a pas changé.
- Comportement d'une case d'une ligne gardé : Entrée valide la fenêtre, Tab passe à la case suivante, un collage de plusieurs lignes devient une seule ligne, 200 caractères au plus, Ctrl+Z.
- Soulignement rouge ondulé (rouge des dépenses du thème). Clic droit : jusqu'à 5 corrections en gras, « Ajouter au dictionnaire », « Ignorer », puis le menu habituel.
- Ne sont pas soulignés : les mots des libellés, catégories et sous-catégories, et les noms des comptes.
- Si l'ajout au dictionnaire échoue, une boîte le dit en clair.
- `conftest.py` : le dictionnaire personnel des tests est toujours dans un dossier temporaire.
- Tests : 21 neufs, dans les vraies fenêtres ; suite complète 1 167 sur 1 167, puis 158 tests des fenêtres de saisie relancés après le réglage de la hauteur ; Ruff sans erreur.
- Captures hors écran, en clair et en sombre : même hauteur que le Libellé (27 px), menu en français avec la traduction de Qt.
- Mesure : 0,1 s de plus à l'ouverture de la fenêtre avec 20 000 opérations inventées.
- Piège trouvé : `QTest.keyClicks` fait planter Python sur une lettre accentuée (même sur un `QLineEdit` ordinaire). Les tests tapent les accents par `QKeyEvent`.

**Pourquoi.** Étape 4 du plan validée par l'auteur.
**Reste.** Étape 5, l'exe : embarquer le dictionnaire (`--collect-data spellchecker`), mesurer la taille, essayer à l'écran. Puis la notice. Décider si `mots-perso.txt` va dans les sauvegardes et l'export. Rien n'est installé ni publié.

## 05-11-2026 — Correcteur d'orthographe : le module, sans interface

**Fait.** Nouveau module `comptesbudget/orthographe.py`, sans Qt, qui s'appuie sur `pyspellchecker` 0.9.1 (MIT, dictionnaire français de 0,5 Mo). Il signale les mots inconnus d'un texte (position, longueur), propose jusqu'à 5 corrections et retient un dictionnaire personnel `mots-perso.txt` à côté de la base. Ce fichier est réécrit d'un seul coup et n'est jamais écrasé s'il était illisible. Le module ne vérifie jamais les mots de moins de 3 lettres, ceux qui contiennent un chiffre, les sigles, les marques (majuscule au milieu du mot), les mots ignorés pendant la séance ni ceux tirés des libellés et des catégories. « œ » est lu « oe ». `requirements.txt` : `pyspellchecker` seulement à partir de Python 3.10. 29 tests neufs ; suite complète : 1 146 tests sur 1 146 ; Ruff (règle F) sans erreur. Essai préalable sur 24 exemples inventés : 1 mot signalé à tort sur 12 phrases justes (« sœur », corrigé depuis), 11 fautes sur 12 trouvées, bonne correction en tête 9 fois sur 12. Plan : `F:\Projets\livrables\plan-correcteur-pecule-05-11-2026.md`.
**Pourquoi.** Demande de l'auteur : un correcteur français pour la case « Note ». Option A retenue : le correcteur est facultatif, sans module Pécule marche comme avant, et la promesse « Python 3.9 » reste vraie (le module exige 3.10).
**Reste.** Étape 4 : la case Note des fenêtres Opération et Virement (`QLineEdit` à remplacer par une case d'une ligne qui sait souligner, menu du clic droit). Étape 5 : l'exe (embarquer le dictionnaire, `--collect-data spellchecker`, mesurer la taille). Puis la notice. Pas encore vu : faut-il copier `mots-perso.txt` dans les sauvegardes et l'export ?

## 05-11-2026 — Commentaires : « Toute la période »

**Fait.** Les commentaires et docstrings qui citaient encore l'ancien nom « Toutes périodes » (`constants.py`, `ui/report.py`, `ui/widgets.py`, `ui/views/bilan.py`, trois tests) disent « Toute la période », le nom affiché depuis le 08-10-2026. Valeur interne `all` inchangée ; les deux docstrings qui racontent l'ancien nom sont gardées. Tests concernés : 148 sur 148 ; Ruff (règle F) sans erreur.
**Pourquoi.** Relecture de tous les .md : écart signalé entre le code et l'écran.
**Reste.** Rien ; pas d'exe, aucun changement visible.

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
> L'auteur le 07-09-2026 et rappelée le 25-09-2026 : **aucun nom de personne,
> aucune adresse e-mail, aucun numéro de compte ou de carte, aucun montant
> réel** de l'auteur, de ses proches ou des utilisateurs. Écrire « son épouse »,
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
**Puis.** Version 1.42.4 (journal de version et Lisez-moi), boîte revue en thème sombre sur la même base d'essai, exe construit et déployé chez l'auteur.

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
**Pourquoi.** L'auteur veut avoir la version Linux prête, sans la publier pour
l'instant. Pécule seul : c'est l'appli qui a d'autres utilisateurs.
**Reste.** Rien n'a encore tourné sous Linux : installer WSL (avec l'accord
de l'auteur), lancer le script, essayer l'AppImage à l'écran. Ensuite seulement,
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

**Pourquoi.** Demande de l'auteur, qui a choisi la voix parmi neuf. La première fin (« importer, ranger, prévoir » en mots isolés) était lue dans une autre langue : une voix multilingue devine la langue d'après le texte. Elle est réécrite en vraie phrase ; l'auteur a écouté et validé le résultat.

**Reste.** Partira avec la sortie du 01-11.

## 27-10-2026 — Vidéo de présentation sur le site et dans le README

**Fait.** Vidéo de présentation (48 s, 3,1 Mo, données d'exemple) ajoutée dans `docs/media/pecule-presentation.mp4` ; le site la lit en tête de la rubrique « Aperçu », avec une affiche tirée de son écran titre (`video-affiche.jpg`), sans lecture automatique. Le README affiche à la même place une image avec un bouton ▶ (`video-apercu.jpg`) qui ouvre la vidéo sur le site (`#video`). Essai sur le site servi en local : la vidéo se charge et se lit (1920×1080, 48 s). Contrôle de publication vert, 918 tests sur 918. Commit local, rien poussé.

**Pourquoi.** Demande de l'auteur. GitHub ne lit pas dans un README une vidéo rangée dans le dépôt ; son lecteur intégré exige un envoi par le site github.com, qui publierait aussitôt, hors du rythme mensuel. L'image cliquable part avec le reste à la sortie.

**Reste.** Partira avec la sortie du 01-11. Contenu de la vidéo relu sur une image toutes les 3 secondes, pas image par image ; la bande son n'a pas été écoutée.

## 26-10-2026 — Lisez-moi.txt accentué

**Fait.** `Lisez-moi.txt`, livré dans l'archive et l'installeur, était écrit entièrement sans accents, avec « << >> » pour guillemets et « ... ». Il retrouve accents, « » et « … » ; le contenu ne change pas. La première ligne (« PECULE - version 1.41.28 ») garde sa forme : le contrôle de livraison y lit le numéro. Nouveau test `tests/test_lisez_moi.py`. Suite complète : 918 tests passés. Commit `301e34e`, rien poussé.
**Pourquoi.** Contrôle du français des trois applis du 26-10 : c'était l'écart le plus visible des textes livrés, à corriger avant la sortie du 01-11.
**Puis, avec l'accord de l'auteur.** ZIP et installeur 1.41.28 refaits depuis le même `dist\Pecule` : le programme est identique au ZIP du 25-10, fichier par fichier (179 sur 179), seul `Lisez-moi.txt` change. Nouvelle empreinte du ZIP reportée dans `bucket/pecule.json` et le manifeste Winget 1.41.28 (commit `cffb5e4`). `Pecule-Setup.exe` et sa copie `Pecule-Setup-1.41.28.exe` remplacés ; les anciens fichiers sont gardés hors du dépôt. Contrôle de publication : **PRÊT, tout vert** (918 tests).
**Puis, installation d'essai** (demande de l'auteur) : `Pecule-Setup.exe` en silence dans un dossier temporaire, sans raccourci de Bureau ; code 0. Les 180 fichiers du programme installé sont identiques à `dist\Pecule`, le Lisez-moi installé est celui du dépôt octet pour octet, et le Bloc-notes l'affiche avec ses accents (UTF-8). Menu Démarrer : « Pécule » et « Lisez-moi » ; version inscrite 1.41.28. Désinstallation silencieuse, code 0 : dossier, inscription de désinstallation et menu Démarrer retirés, aucun dossier de données créé ; la vraie base est inchangée (même empreinte avant et après).
**Reste.** Programme installé non lancé lors de l'essai (identique à celui essayé le 25-10). Publication le 01-11, après l'accord de l'auteur.

## 25-10-2026 — 1.41.28 : la correction du bouton des règles entre dans la sortie du 01-11

**Fait.** Le contrôle de publication a bloqué sur la correction de la séance du 20-10 (7), restée non commitée. Le test a été rejoué contre l'ancien code (échec : la catégorie choisie à la main repassait dans celle de la règle), puis avec la correction (réussi). Numéro passé en 1.41.28 (`APP_VERSION`, journal de version de `constants.py`, en-tête et nouveautés de `Lisez-moi.txt`), puis le tout commité.
**Pourquoi.** Décision de l'auteur : la correction part avec la publication, plutôt que d'attendre la sortie suivante. Elle protège les classements faits à la main, pour tous les utilisateurs.
Exe 1.41.28 construit et déployé chez l'auteur le même jour : contrôle de livraison passé, correctif retrouvé dans l'exe construit (et absent de l'ancien), base identique au déploiement (même empreinte), titre « Pécule — v1.41.28 ». Réserve `Pecule.exe.avant-1.41.28` à côté.
Réserve avant-1.41.27 mise à la Corbeille avec l'accord de l'auteur ; avant-1.41.28 reste le filet.
Sortie préparée en local, à partir de l'exe déployé : ZIP `Pecule-1.41.28-win64.zip` (180 fichiers, archive conforme) et `Pecule-Setup.exe` dans `dist/`, empreinte du ZIP reportée dans Scoop et Winget, manifestes Winget et notes renommés de 1.41.23 en 1.41.28, « Version publiée » du README (avec Qonto, Imprimer…, échéance sautée et le bouton des règles), `softwareVersion` du site. Les notes de version reprennent tout depuis la 1.41.2, mode sombre et corrections de l'audit compris. Contrôle `--publication` : aucun bloquant, numéro à ses 7 emplacements, 915 tests sur 915, captures seules « à voir ».
Captures du site refaites sur le jeu inventé, regardées une à une (menu « Imprimer… », bouton « Sauter cette échéance », v1.41.28 ; les anciennes montraient encore « Rapport mensuel » et v1.41.22), puis validées par l'auteur. Contrôle `--publication --captures-verifiees` : PRÊT, tout est vert (915 tests sur 915).
Installeur 1.41.28 essayé sans rien laisser : installation silencieuse dans un dossier temporaire (sans raccourci au Bureau), appli ouverte sur une copie de la base (titre « v1.41.28 »), mise à jour par-dessus sur place, puis désinstallation ; ni programme, ni entrée « Applications », ni menu Démarrer restants ; base de l'auteur et copie inchangées à chaque étape. Le dossier `%LOCALAPPDATA%\Pecule`, vide et présent avant l'essai (28-09), a ensuite été retiré à la demande de l'auteur (`rmdir`, qui refuse un dossier non vide).
À la relecture, l'auteur a fait retirer l'import Qonto des notes de version puis du README : Qonto est une banque pour les professionnels, sans compte personnel. L'import reste dans l'appli, et le Lisez-moi (dans le ZIP et l'installeur) le cite encore, pour ne pas refaire l'archive. Contrôle `--publication --captures-verifiees` : PRÊT avant la retouche du README (915 tests), puis rapide après (sans tests, tout le reste vert).
Notes de version relues et validées par l'auteur le même jour.
**Reste.** Le 01-11, après accord de l'auteur : push, release v1.41.28 avec `Pecule-1.41.28-win64.zip` et `Pecule-Setup.exe`, retéléchargement et comparaison des empreintes, puis soumission Winget. Si le code change d'ici là : nouveau numéro et tout refaire. En bas du Bilan, la sixième ligne des trois listes est coupée par le bord de la capture (défaut déjà présent avant, laissé tel quel). Le 01-11 : push, release v1.41.28 avec les deux fichiers, retéléchargement et comparaison des empreintes, puis soumission Winget. Fichiers de la sortie à refaire en 1.41.28 : README, site, Scoop, Winget, ZIP, installeur, notes de version. Captures du site à regarder.

## 20-10-2026 (7) — « Appliquer aux opérations existantes » ne remplace plus un classement

**Fait.** Le bouton « 🔄 Appliquer aux opérations existantes » de la fenêtre des règles (`rules_view.py`, `apply_all`) ne range plus que les opérations encore « Non classé » ; une opération déjà classée garde sa catégorie, et le message de fin dit combien ont été laissées telles quelles. Avant, il rejouait toutes les règles sur toute la base, sans question préalable, et remplaçait les catégories corrigées à la main (sauf règle « ne pas écraser »). Test d'abord (`tests/test_appliquer_regles_existantes.py`, en échec avant : la catégorie choisie à la main repassait dans celle de la règle) ; suite complète : 915 tests passés. Notice (section Règles auto) complétée.
**Pourquoi.** Des achats reclassés à la main dans une autre catégorie, pour que des avances remboursées s'annulent, seraient repartis dans la catégorie du marchand au premier appui. Décision de l'auteur : « il ne faut pas écraser les modifications faites ». Pécule ne retient pas quelles catégories ont été choisies à la main ; marquer ces corrections aurait demandé une colonne de plus et n'aurait pas protégé celles déjà faites : on protège donc tout ce qui est déjà classé.
**Reste.** Conséquence voulue : changer la catégorie d'une règle ne reclasse plus l'historique déjà classé par ce bouton ; on passe par l'écran Catégories (« 🏷️ Recatégoriser toutes ces opérations… ») ou par Opérations, une à une. Pas encore dans un exe, ni dans le journal de version de `constants.py` (à écrire avec le prochain numéro), ni commité.

## 20-10-2026 (6) — 1.41.27 : import de l'export Qonto

**Fait.** `csv_import.py` reconnaît l'export des opérations de Qonto et le réécrit en relevé ordinaire avant l'import habituel (`releve_qonto_vers_csv`, comme pour le relevé LCL sans titres) : libellé pris dans « Nom de la contrepartie », date dans « Date de l'opération (local) », date de valeur dans « Date de la valeur (local) », montant dans « Montant total (TTC) » (ni TVA, ni Débit/Crédit, ni Solde), moyen de paiement en type, référence et note en informations. Titres français (export de l'appli) ou anglais (page d'aide de Qonto), séparateur point-virgule, virgule ou tabulation, dates avec heure, « année d'abord » ou à la française. Les catégories de trésorerie de Qonto ne sont pas reprises : les règles de Pécule classent. Test d'abord (`tests/test_import_qonto.py`, 9 cas, tous en échec avant avec le message « Aucune ligne de ce fichier ne nomme les colonnes ») ; suite complète : 914 tests passés. Essai sur un vrai export converti en CSV, dans une base jetable : toutes les lignes importées, somme des montants identique au fichier, aucun libellé vide, réimport sans doublon.
**Pourquoi.** Un export Qonto était refusé : aucune colonne « libellé », et des dates suivies d'une heure que Pécule ne lit pas. La date d'opération plutôt que la date de valeur : celle-ci est vide tant que l'opération est « En cours ». Choix de l'auteur : les opérations « En cours » entrent non pointées ; au prochain import, devenues « Exécuté », elles sont reconnues comme doublons et pointées. Une opération refusée ou annulée n'est pas importée.
**Reste.** Non vérifiés sur le site de Qonto : le séparateur et le format des dates du CSV qu'il produit (d'où les variantes acceptées). Le fichier .xlsx n'est pas lu directement : il faut l'enregistrer en CSV. README à compléter à la publication. Essai complémentaire : un vrai CSV sorti directement de Qonto (point-virgule, UTF-8, dates « jj/mm/aaaa hh:mm ») s'importe sans retouche dans une base jetable, toutes lignes, même somme, réimport sans doublon. Notice et Lisez-moi complétés ; numéro passé en 1.41.27 pour l'exe déployé chez l'auteur. Exe 1.41.27 construit et déployé le même jour : contrôle de livraison passé (914 tests sur 914), correctif retrouvé dans l'exe installé, base identique au déploiement, titre « v1.41.27 ». Essai à l'écran dans un bac à sable (copie de l'exe, base et export Qonto inventés) : 3 opérations importées, celle « En cours » non pointée ; l'export suivant, où elle est « Exécuté », donne 3 doublons et la pointe. Windows Sandbox n'est pas activé sur le PC (non essayé). Réserve avant-1.41.26 mise à la Corbeille avec l'accord de l'auteur ; avant-1.41.27 reste le filet.

## 20-10-2026 (5) — 1.41.26 : sauter une échéance « cette fois-ci »

**Fait.** Chaque récurrence retient ses dates sautées (colonne `sautees` de la table `recurring`, ajoutée sans toucher aux lignes existantes ; transportée par l'export JSON, tolérée absente dans un ancien export). `generate_occurrences` ne les produit plus : le bandeau du mois, le solde prévu, le prochain découvert, l'assistant « Générer les échéances » et le Prévisionnel cessent tous de les attendre. Deux façons de sauter : supprimer une échéance prévue ⏳ dans les Opérations pose la question (« Sauter cette fois-ci » / « Continuer de l'attendre », et « Annuler » rétablit aussi l'attente) ; dans le Prévisionnel, le bouton « ⏭ Sauter cette échéance » / « ↩ Rétablir cette échéance » agit sur la prévision choisie. Les prévisions montrent aussi les échéances du mois en retard et, en italique, celles qui sont sautées. Le bandeau du mois nomme désormais une échéance en retard, marquée « (en retard) ». Notice et Lisez-moi à jour ; la notice décrit aussi l'invitation de la séance (4). Tests d'abord (`tests/test_echeance_sautee.py`, 16 cas), échouant avant ; suite complète : 905 tests passés. Vérifié sur une copie de la vraie base (l'originale inchangée, même empreinte) : sorties à venir d'octobre ramenées au seul prélèvement restant, novembre toujours attendu ; aperçus des deux écrans relus.
**Pourquoi.** Une échéance mensuelle à montant variable n'avait rien prélevé ce mois-ci ; l'utilisateur avait supprimé sa ligne prévue, mais le Prévisionnel, ne voyant plus d'opération qui la couvre, la recomptait : le bandeau annonçait des sorties à venir trop fortes, et la ligne fautive, datée d'avant aujourd'hui, n'était nommée nulle part. Choix de l'auteur : retenir le saut dans la base (plutôt qu'une ligne à 0 €). Une colonne plutôt qu'une table à part : même service, et la fusion JSON la transporte sans nouveau code.
**Reste.** Exe 1.41.26 construit et déployé chez l'auteur le même jour (correctif retrouvé dans l'exe, base identique au déploiement, titre « v1.41.26 », colonne ajoutée à l'ouverture, 42 récurrences intactes) ; la réserve précédente est à la Corbeille, avant-1.41.26 reste le filet. À l'auteur : sauter l'échéance du 15-10 dans le Prévisionnel. Partira avec la publication du 01-11.

## 20-10-2026 (4) — Relevé non reconnu : invitation à envoyer la forme du fichier

**Fait.** Quand un CSV ne donne aucune opération, la boîte « Import incomplet » se termine par une invitation : indiquer sa banque et recopier seulement la ligne des titres des colonnes, par « 💬 Votre avis », sans montant, libellé ni numéro de compte. Texte unique `INVITATION_FORMAT` (`csv_import.py`), ajouté dans `_import_files` (`ui/main_window.py`). Test d'abord (`tests/test_invitation_format_inconnu.py`, 3 cas : séparateur virgule, dates année d'abord, import réussi sans invitation), il échouait avant. Suite complète : 889 tests passés. Texte vérifié sur un fichier inventé.
**Pourquoi.** Décision de la séance (3) : attendre les retours des utilisateurs. Or un utilisateur dont l'import échoue écrit rarement ; l'invitation au bon moment augmente les chances d'un retour exploitable.
**Reste.** Pas d'exe construit : partira avec la prochaine version (nouveau numéro au prochain exe). Fait dans la même séance : la page d'aide « Mon relevé ne s'importe pas » (`docs/import-csv-problemes.html`, rubrique « Toujours bloqué ? ») demande aussi la ligne des titres et cite le bouton « Votre avis » ; vérifiée dans le navigateur. Elle sera en ligne à la publication du 01-11.

## 20-10-2026 (3) — Tester les CSV d'autres banques

**Fait.** Import CSV examiné en lecture seule et sources publiques consultées. Recommandations conservées dans `F:\Projets\livrables\pecule-csv-autres-banques-2026-10-20.md` : structures neutralisées, fichiers fictifs avec résultats attendus et essais chez des utilisateurs ; réglage des colonnes avec aperçu proposé. Quatre fichiers de tests ciblés lancés : 88 tests sur 88 réussis.
**Pourquoi.** Vérifier les différences de formats sans confondre un exemple inventé avec une preuve de compatibilité bancaire. Le séparateur point-virgule imposé et les dates ISO refusées restent les premières limites à traiter.
**Décision.** L'auteur choisit d'attendre les retours des utilisateurs volontaires (structure de leur CSV) plutôt que de développer le réglage des colonnes maintenant.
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
veulent pouvoir imprimer les trois. Décision de l'auteur : après la sortie du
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
Corbeille avec l'accord de l'auteur, avant-1.41.20 gardée.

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
**Déployé.** Version **1.41.7** installée chez l'auteur le même jour (contrôle de livraison passé, fonction vérifiée dans l'exe, base inchangée, titre « v1.41.7 »). Réserve : la 1.41.6 seule ; la 1.41.5 mise à la Corbeille.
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

