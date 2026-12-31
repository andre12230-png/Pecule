# Pécule 1.43.16

Pécule change d’allure. Vos comptes, vos règles et vos budgets, eux, ne changent pas : la mise à jour les reprend tels quels.

## Nouveautés

- **Nouvelle allure** : les cinq écrans (Bilan, Opérations, Budget, Catégories, Prévisionnel) se choisissent dans le menu de gauche, à la place des onglets. « Importer un relevé » et « Nouvelle opération » sont en haut de chaque écran, à droite de son titre. Les outils sont rangés dans « Imprimer… », « Mes données… » et « Aide… ». Le Bilan montre la répartition des dépenses en barres, avec le montant et la part de chaque catégorie. En thème clair comme en thème sombre.
- **Ventiler une opération** entre plusieurs catégories (un ticket de supermarché, par exemple) : clic droit, puis « ✂ Ventiler entre plusieurs catégories… ». Budget, Bilan et Catégories comptent chaque part dans sa catégorie ; le montant, la date et le pointage de l’opération ne changent pas.
- **Joindre une facture** à une opération (PDF ou image) : clic droit, puis « 📎 Joindre une facture… ». Pécule en garde sa propre copie. « 📎 Rapprocher des factures » relie tout un dossier d’après la date, le montant et le magasin écrits dans le nom des fichiers ; rien n’est joint sans votre accord.
- **Période au choix** dans les Opérations : le bouton « 📅 Du … au … » affiche les opérations entre deux dates, avec des raccourcis (30 derniers jours, trimestre précédent, depuis le début de l’année…). L’export CSV et l’impression suivent.
- **Détail d’une ligne du Bilan** : un clic droit sur une catégorie, une source de revenus, une grosse dépense qui regroupe plusieurs opérations ou l’encours carte affiche les opérations qui la composent.
- **Pécule plus rapide**, à l’ouverture comme à chaque changement, surtout avec plusieurs années d’opérations.
- **Tri des Opérations** retenu d’une ouverture à l’autre.
- **« Enregistrer et nouvelle »** reprend la date de l’opération que vous venez d’enregistrer. Changer de compte garde la période affichée, si l’autre compte a des opérations à cette date.
- **Envois Wero** : seul le nom du destinataire s’affiche ; le libellé complet de la banque reste lu par les règles et la recherche.
- L’export vers une autre installation emporte aussi les ventilations et les factures jointes.

## Corrections

- **Solde après un archivage** : une opération saisie ou importée plus tard, à une date déjà archivée, compte désormais dans le solde.
- **Fausse alerte « fichier abîmé »** : après une coupure de courant pendant un enregistrement, Pécule revient seul à l’état d’avant. Si un autre programme occupe vos comptes, il le dit, et vous conseille de ne rien remplacer.
- **Relevé CSV avec un guillemet jamais fermé** : les lignes suivantes ne sont plus perdues.
- **Fusionner un export** : les noms d’enseignes reçus servent tout de suite, sans redémarrer.
- **Barre d’espace** : elle fonctionne de nouveau dans les cases Catégorie et Sous-catégorie. On peut taper un nom de plusieurs mots.
- **Prévisionnel** : une échéance déjà saisie n’est plus comptée deux fois ; le calendrier de la date de fin s’ouvre sur le mois en cours, et non plus en 1900.
- **Import** : un frais de la banque qui cite le « débit différé » n’est plus écarté ; la dernière opération d’un fichier QIF incomplet est gardée ; un montant écrit « 1,250 » est lu comme 1 250 € et signalé dans le compte rendu ; un nom de catégorie que vous employez déjà est gardé tel quel.
- **Outils de catégories** : « Suggérer des catégories » ne touche plus qu’aux opérations « Non classé », et « Nettoyer les catégories » montre les changements à cocher. Un classement que vous avez choisi n’est plus défait.
- **« Chercher les doublons »** ne coche plus rien d’avance, et la question posée avant de supprimer une opération la nomme.
- **Saisie** : la sous-catégorie proposée est la dernière employée, ou celle de votre règle automatique. Un clic dans la case Montant sélectionne tout le montant ; Entrée passe ensuite au libellé s’il est vide.
- **Petits écrans** : la colonne Libellé n’est plus écrasée quand la fenêtre est étroite, et le menu de gauche n’est plus rogné quand sa barre de défilement apparaît. Un menu ou une liste déroulante ouverts près du bas de l’écran ne passent plus sous la barre des tâches.
- **Sauvegarde externe** : si la clé est pleine ou retirée pendant la copie, Pécule efface la copie incomplète, qui pouvait passer pour une bonne sauvegarde ; le message dit pourquoi elle a échoué.
- **Fermeture** : fin d’un plantage rare qui pouvait survenir juste après avoir quitté Pécule.
- **Documents en PDF** : dans le Bilan et le rapport du mois, l’icône du titre ne couvre plus le nom « Pécule ». Dans la liste des opérations, « pointée » est écrit en toutes lettres, à la place d’une coche qui disparaissait.
- L’import rouvre le dernier dossier choisi ; l’export vers une autre installation et l’enregistrement en PDF proposent votre dossier Documents.
- Un compte sans aucune opération invite à importer un relevé, au lieu de conseiller de changer de période.
