# Pécule 1.42.29

## Nouveautés

- **Solde dans les Opérations** : une colonne « Solde » donne le solde du compte après chaque opération (elle ne change pas quand on filtre), et un récapitulatif sous le tableau affiche Débit, Crédit, Total, Solde en banque (celui du Bilan) et Solde final (toutes les opérations, pointées ou non). La colonne est reprise dans la liste imprimée et dans l’export CSV.
- **Virement de compte à compte** : le bouton « Virement » de l’onglet Opérations crée d’un coup la sortie et l’entrée, liées. Une correction ou une suppression suit sur l’autre compte ; l’import des relevés les complète sans doublon. Pécule ne passe aucun ordre à votre banque.
- **Taille du texte** réglable dans Paramètres : Normale, Grande ou Très grande.
- **Échéances du mois** : à la première ouverture du mois, Pécule annonce les échéances du Prévisionnel pas encore enregistrées, et ouvre sur demande l’assistant pour les créer.
- **« Dupliquer… »** au clic droit sur une opération : la fenêtre Nouvelle opération s’ouvre déjà remplie, sans le pointage.
- **Correcteur d’orthographe** dans la case Note : les mots inconnus sont soulignés en rouge, un clic droit propose des corrections ou les ajoute à votre dictionnaire.
- **Recherche** : le menu « Dans » cherche dans le libellé seul ou la note seule ; un montant tapé avec ses centimes (1,03) ne trouve que ce montant exact. La Recherche globale s’imprime et s’enregistre en PDF, s’ouvre au bouton « Modifier… » ou à la touche Entrée, et signale quand elle dépasse 500 résultats.
- Les **règles** lisent aussi les informations du relevé : un remboursement se distingue d’un versement qui porte le même libellé.
- Budget : « Ajouter un budget… » pour une catégorie absente du tableau, « Modifier le budget… » pour la ligne choisie.
- Petit bouton **« 🚪 Quitter »** en bas du menu de gauche, et raccourci Ctrl+Q.
- **Fenêtre « À propos de Pécule »**, ouverte par le bouton « À propos » en bas du menu de gauche : numéro de version, licence libre MIT, absence de garantie, et un bouton « 🌐 Page du projet sur GitHub ».
- **Fenêtre « À propos de l'auteur »**, ouverte depuis la précédente : qui a écrit Pécule, et d'où.

## Corrections

- **Relevés LCL** sans ligne de titres (fichier « T_cpte_… ») : l’import n’est plus refusé quand les lignes de solde du début et de la fin sont courtes.
- **Import sans doublon** : un relevé qui recouvre une période déjà saisie à la main n’est plus importé sans question (Pécule annule, puis vous demande quoi faire) ; une saisie que la banque passe un autre jour (prévue le 4, prélevée le 5) est complétée par la ligne du relevé ; une saisie prévue reste rattachée à la ligne qui porte son montant exact.
- Une saisie n’est plus perdue si l’enregistrement échoue (base occupée, disque plein) : la fenêtre reste ouverte pour réessayer.
- Une opération corrigée à la main ne bloque plus l’import. Les très longs relevés s’importent d’un bloc, et le compte rendu cite chaque ligne écartée avec sa raison.
- Relevés à deux colonnes de libellé (Caisse d’Épargne et autres banques BPCE) : le libellé détaillé est gardé pour les règles et la recherche.
- L’export vers une autre installation emporte aussi les correspondances de libellés, les catégories masquées et l’encours carte, sans rien écraser. Fusionner un ancien export ne remplace plus les budgets plus récents d’un autre compte.
- L’archivage prévient avant de changer le solde comptable ; les erreurs imprévues s’affichent en clair.
- Thème sombre : les cases de saisie et les listes déroulantes ont un contour visible. En taille Grande, le contour des cases à cocher reste entier.
- **Colonne Solde** : quand plusieurs opérations ont la même date, les lignes se lisent dans l’ordre du calcul du solde, de ligne en ligne.
- **Fenêtre « Mise à jour »** : elle s’agrandit quand le message de confirmation apparaît ; la fin du texte n’est plus coupée.
- Textes relus dans toute l’application et la notice (titres des boîtes, boutons qui disent l’action, mois à la française, accords) ; le filtre Type ne montre plus « Chèque » en double ; les colonnes Catégorie, Sous-catégorie et Type laissent plus de place au libellé.
