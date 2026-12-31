"""Constantes et données de configuration (catégories, couleurs, règles)."""
import os
import re
import sys

def _app_dir() -> str:
    """Dossier du PROGRAMME : à côté du .exe en mode gelé, sinon le dossier
    racine du projet — celui du lanceur pecule.py, où se trouve
    Budget.ico. Ce dossier est remplacé lors d'une mise à jour : n'y ranger
    que ce qui est livré avec l'application, jamais les données."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    # Ce module est dans comptesbudget/ ; on remonte d'un cran vers la racine.
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fichier_livre(nom: str) -> str:
    """Chemin d'un fichier livré avec l'appli (icône, portrait) : à côté du
    programme, sinon dans les données de l'exe (dossier interne de
    PyInstaller). Renvoie « » si le fichier est introuvable."""
    candidats = [os.path.join(_app_dir(), nom)]
    if hasattr(sys, "_MEIPASS"):
        candidats.append(os.path.join(sys._MEIPASS, nom))
    return next((c for c in candidats if os.path.exists(c)), "")


def _data_dir() -> str:
    """Dossier des DONNÉES : comptes.db et le dossier des sauvegardes.

    Deux cas, pour ne rien changer chez ceux qui utilisent déjà le logiciel :

    - S'il existe déjà un comptes.db à côté de l'application, c'est celui-là
      qui sert et rien ne bouge : l'installation reste « portable », comme
      dans les versions précédentes. C'est aussi le cas avec Scoop, dont le
      mécanisme « persist » place justement le fichier à cet endroit.
    - Sinon — installation neuve, Winget, futur installateur — les données
      vont dans le dossier personnel de l'utilisateur. C'est indispensable :
      un gestionnaire de paquets remplace le dossier du programme à chaque
      mise à jour, et emporterait la base avec lui.
    """
    if os.path.exists(os.path.join(_app_dir(), "comptes.db")):
        return _app_dir()
    if sys.platform.startswith("linux"):
        # Sous Linux, l'endroit habituel des données d'un logiciel est
        # ~/.local/share (ou le dossier désigné par XDG_DATA_HOME).
        base = (os.environ.get("XDG_DATA_HOME")
                or os.path.join(os.path.expanduser("~"), ".local", "share"))
    else:
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    dossier = os.path.join(base, "Pecule")
    try:
        os.makedirs(dossier, exist_ok=True)
    except OSError:
        # Cas très improbable (droits, disque plein) : plutôt que d'échouer au
        # démarrage, on retombe sur l'ancien comportement.
        return _app_dir()
    return dossier


DB_PATH = os.path.join(_data_dir(), "comptes.db")

# Fichier d'échange JSON (historique). La synchronisation automatique avec
# l'application HTML a été retirée en 1.9.5 (l'app HTML est archivée dans
# archive/) ; le moteur de fusion plus bas est conservé : il permettrait de
# réimporter/fusionner un tel fichier si besoin.
SYNC_PATH = os.path.join(_data_dir(), "comptes_sync.json")
# 3 depuis la 1.24.0 : le fichier porte aussi les comptes.
SYNC_VERSION = 3


# Version applicative — incrémentée à chaque amélioration
# 1.8.0 : onglet Sous-catégories, pré-remplissage du prévisionnel depuis
#         l'historique, harmonisation des libellés, autocomplétion et
#         pré-remplissage intelligent des formulaires, héritage de la
#         catégorie/sous-catégorie à l'import CSV.
# 1.9.0 : synchronisation automatique via fichier partagé (OneDrive) avec
#         fusion par enregistrement (dernière modification gagne), horodatage
#         et pierres tombales pour propager les suppressions.
# 1.9.1 : le solde initial et la date initiale sont aussi synchronisés
#         (fusion par horodatage).
# 1.9.2 : (app HTML) mise en page mobile responsive — version alignée.
# 1.9.4 : sauvegarde quotidienne automatique de la base dans « sauvegardes/ »
#         (au lancement, rotation sur 10 jours).
# 1.9.5 : retrait de l'application HTML et de la synchronisation automatique
#         (app HTML archivée dans archive/ ; moteur de fusion conservé dormant).
# 1.9.6 : alertes budget sur le Bilan — bandeau rouge/orange quand une
#         catégorie dépasse (ou approche à 85 %) son budget du mois en cours.
# 1.9.7 : rapport mensuel imprimable (🖨 dans la barre d'outils) — synthèse,
#         budgets, dépenses par catégorie, top dépenses ; aperçu, PDF, papier.
# 1.9.8 : recherche globale (🔎 / Ctrl+F) dans tout l'historique — libellé,
#         note, catégorie, montant, date ; double-clic pour modifier.
# 1.9.9 : correctif — la touche Entrée ne ferme plus la recherche globale
#         (et ne déclenche plus de bouton par accident dans le rapport).
# 1.10.0 : les règles distinguent débit/crédit (champ « Sens ») — un
#          remboursement ne retombe plus dans la catégorie de dépense ;
#          règles existantes reclassées (Revenus→crédit, autres→débit),
#          « Mémoriser » hérite du sens de l'opération.
# 1.10.1 : solde de départ non pré-rempli (invite au 1er lancement) ;
#          notice intégrée mise à jour (onglet Sous-catégories, recherche
#          globale, rapport mensuel, harmonisation des libellés).
# 1.11.0 : interface — les actions passent dans un menu vertical à gauche
#          (au lieu de la barre d'outils horizontale) ; raccourci Ctrl+F
#          conservé. Aligne la disposition sur les interfaces native et Qt.
# 1.12.0 : import CSV — encodage UTF-8 reconnu, montants illisibles signalés
#          (jamais enregistrés à 0 €), écritures groupées (~70× plus rapide) ;
#          recherche des montants et dates dans l'onglet Opérations, saisie
#          « comme à l'écran » (-45,30 €) acceptée partout ; Doublons avec
#          liste de vérification à cocher avant suppression ; export JSON
#          complet (réglages inclus) + nouveau bouton « Restaurer (JSON) » ;
#          budget annuel au prorata des mois couverts ; validation aussi à
#          la modification d'une opération ; notice et glossaire à jour.
# 1.12.1 : correctif IMPORTANT de l'import CSV — les opérations saisies à la
#          main (sans référence bancaire) étaient réimportées en double
#          depuis le relevé (la détection ne comparait que la référence).
#          Doublon désormais reconnu par référence OU par libellé nettoyé.
#          Les catégories des exports BPCE (« A categoriser… », « Revenus et
#          rentrees d'argent »…) sont ramenées aux catégories de l'app.
# 1.13.0 : pointage automatique à l'import — si le relevé contient une
#          colonne « Pointage » (« x » = passée en banque, format BPCE),
#          les nouvelles opérations arrivent pointées et les opérations
#          déjà enregistrées sont confirmées (jamais dépointées). L'import
#          annonce le nombre d'opérations pointées automatiquement.
# 1.13.1 : l'import reconnaît aussi les doublons des SAISIES MANUELLES dont
#          le libellé diffère de celui de la banque (« Omnishop » saisi à la
#          main vs « CREDIPLUS » sur le relevé) : face à une saisie manuelle,
#          même date + même montant suffisent. Limité aux saisies manuelles
#          pour ne jamais confondre deux opérations importées distinctes.
# 1.13.2 : correctif d'affichage — la tuile « Solde pointé » du Bilan restait
#          verte même quand le solde était négatif. Elle suit désormais le
#          signe du montant (vert si positif, rouge si négatif), comme les
#          tuiles « Solde bancaire », « Mouvement net » et « Taux d'épargne ».
# 1.13.3 : le liseré coloré en haut des tuiles du Bilan suit lui aussi le
#          signe du montant, et plus seulement le chiffre. Concerne les
#          quatre tuiles de solde (Solde bancaire, Mouvement net, Taux
#          d'épargne, Solde pointé) ; Revenus et Dépenses gardent leur
#          couleur fixe puisque leur signe ne change jamais.
# 1.14.0 : carte à débit différé — le KPI « Solde bancaire réel » du Bilan est
#          désormais TOUJOURS calculé en date de valeur, même quand l'affichage
#          est en « date d'opération » : l'encours carte du mois n'entre dans le
#          solde que le 4 du mois suivant, jour du prélèvement de la banque.
#          À la saisie, le type « Carte bancaire » propose automatiquement la
#          date de valeur au 4 du mois suivant l'achat (modifiable : dès que la
#          date est saisie à la main, l'app ne la recalcule plus).
# 1.14.1 : trois correctifs issus de l'audit du 31/07/2026.
#          • Import CSV — une opération du relevé pouvait DISPARAÎTRE sans
#            rien signaler : face à une saisie manuelle, le rapprochement
#            « même date + même montant » écartait la première ligne venue,
#            même sans rapport (une saisie « Café » -4,50 € masquait la
#            boulangerie du même jour au même montant). Ce rapprochement ne
#            s'applique désormais que s'il n'y a aucune ambiguïté ; sinon
#            tout est importé (un doublon visible se corrige, une opération
#            perdue ne se voit pas).
#          • Sélecteur de période — les mois proposés suivent le sélecteur
#            « Date ». En « date de valeur » (le mode par défaut), un achat
#            carte du 28/07 débité le 04/08 n'apparaissait dans AUCUN mois
#            tant qu'août n'existait pas côté date d'opération.
#          • Onglets Budget et Catégories — ils ignoraient le sélecteur
#            « Date » et comptaient toujours en date d'opération : le Bilan
#            pouvait annoncer 0 € de dépenses en juillet pendant que Budget
#            en affichait 100 €. Les quatre vues comptent maintenant les
#            mêmes opérations (l'alerte budget du Bilan comprise).
# 1.15.0 : suite de l'audit du 31/07/2026 — le reste des anomalies relevées.
#          • Encours carte : le bandeau du Bilan reprend désormais les DEUX
#            chiffres de l'espace bancaire (« prochain prélèvement confirmé »
#            = achats pointés, « achats en cours » = pas encore rattachés par
#            la banque, et leur somme). Les trois tuiles précédentes mêlaient
#            mois d'opération et pointage sans correspondre à aucun chiffre
#            vérifiable ; les opérations au-delà du prochain prélèvement sont
#            annoncées à part. Le bandeau affiche aussi le « solde incluant
#            les opérations carte en cours », chiffre mis en avant par la
#            banque : les deux écrans se rapprochent d'un coup d'œil. Une
#            opération en cours peut être un REMBOURSEMENT (crédit) — il vient
#            en déduction de l'encours, d'où « opérations » et non « achats ».
#          • Règles automatiques : comparaison sans accents, comme partout
#            ailleurs (une règle « Café » reconnaît « CAFE »).
#          • « Mémoriser » n'applique plus QUE la règle créée, et demande
#            confirmation en annonçant combien d'opérations changent et
#            lesquelles étaient déjà classées (ce n'est pas annulable).
#            Auparavant toutes les règles étaient rejouées sur toute la base
#            sans prévenir, ce qui pouvait défaire un classement manuel.
#          • « Recatégoriser toutes ces opérations » agit sur la période
#            affichée — ce que l'écran montre — et le rappelle dans la
#            confirmation ; il déplaçait toute la base.
#          • Harmonisation : motifs qui se chevauchaient corrigés —
#            TotalEnergies (facture) ne part plus dans Transports, Boulanger
#            (électroménager) n'est plus de l'Alimentation, « BP » n'attrape
#            plus la Banque Populaire, et « remboursement » ne bascule plus
#            en Revenus (convention : catégorie de la dépense d'origine).
#          • Récurrences : une échéance au 31 ne dérive plus au 28 après
#            février, la fréquence annuelle respecte le jour du mois, et une
#            date de début illisible n'empêche plus l'ouverture.
#          • Libellés : « VIR 123456 » n'est plus réduit à « Vir » — deux
#            virements sans rapport ne peuvent plus être pris l'un pour
#            l'autre, y compris par la détection de doublons.
#          • Rapport mensuel du mois en cours arrêté à aujourd'hui (et non au
#            31), pour annoncer le même solde que le Bilan.
#          • Graphique d'évolution : les mois sans opération apparaissent à
#            zéro au lieu d'être masqués (l'axe du temps était trompeur).
# 1.16.0 : nouveau bandeau « 📅 Ce qui est prévu » sur le Bilan — projection
#          du compte sur 15 jours. Il additionne les opérations déjà
#          enregistrées dont le débit est à venir (l'encours carte) et les
#          échéances du Prévisionnel sans opération correspondante (pas de
#          double compte), et affiche prélèvements attendus, rentrées
#          attendues et SOLDE PRÉVU. Répond à « où en sera mon compte dans
#          quinze jours ? », ce que ni le Bilan ni le Prévisionnel ne
#          disaient : le premier ignorait l'avenir, le second listait les
#          échéances sans les rapprocher du solde.
#          À ne pas confondre avec le « X € d'opérations prévues
#          prochainement » de l'espace bancaire : la banque n'annonce que les
#          prélèvements dont elle a reçu l'avis, ce bandeau les couvre tous —
#          son montant est donc normalement plus élevé.
# 1.16.1 : correctif du bandeau « Ce qui est prévu » — le débit carte annoncé
#          était FAUX. Il additionnait toutes les opérations carte à venir,
#          y compris celles encore « en cours » : un achat de 120 € déjà
#          rattaché au prélèvement et un remboursement de 15 € pas encore
#          traité donnaient 105 € annoncés, alors que la banque prélève bien
#          120 € (le remboursement ira au prélèvement suivant). Seules les
#          opérations POINTÉES (celles que la banque a intégrées au
#          prélèvement) sont désormais comptées ; les autres sont annoncées
#          à part en fin de ligne. Le solde prévu s'en trouve corrigé d'autant.
# 1.16.2 : un REMBOURSEMENT par carte ne suit pas le débit différé — la banque
#          le porte directement au compte courant, il ne vient jamais réduire
#          l'encours de la carte.
#          • À la saisie, le type « Carte bancaire » ne proposait le 4 du mois
#            suivant qu'en regardant le TYPE, sans le sens : un remboursement
#            se retrouvait daté au prochain prélèvement, donc absent du solde
#            pendant des semaines. La date de valeur ne se décale plus que
#            pour les débits, et le rappel « 💳 débit différé » suit le sens.
#          • Bandeau encours : la 3ᵉ tuile devient « Total des achats à
#            débiter » (les crédits n'y entrent plus, ils ne sont pas
#            prélevables). Les opérations en cours restent affichées, achats
#            comme remboursements, pour correspondre à la liste de la banque.
#          • Correctif d'affichage : le rappel du débit différé restait
#            visible après un passage en crédit (isVisible() vaut toujours
#            False tant que la fenêtre n'est pas ouverte → isVisibleTo).
# 1.17.0 : tri des tableaux par clic sur le titre d'une colonne (Opérations,
#          Catégories, Budget, Prévisionnel et recherche globale ; les
#          Sous-catégories l'avaient déjà). Second clic = ordre inverse.
#          Le tri porte sur les VALEURS et non sur le texte affiché : sans
#          cela « 09/01 » passerait après « 10/01 » et « -1 000 € » avant
#          « -90 € ». Chaque cellule range donc sa valeur de tri à part
#          (dates en ISO, montants en nombre, texte sans accents ni casse).
#          Le tri survit aux rechargements — changer de filtre, de période ou
#          pointer une opération ne le remet pas à zéro — et, sur une colonne
#          de date, il suit le sélecteur « Date » de la barre du haut.
#          Cas particulier du Budget : ses barres de progression sont des
#          widgets posés dans les cellules et ne suivraient pas un tri fait
#          par Qt ; les catégories y sont donc triées avant construction des
#          lignes, ce qui garde chaque barre en face de la sienne.
# 1.18.0 : les montants sont écrits sur les graphiques du Bilan.
#          • Évolution mensuelle : le montant figure en blanc dans chaque
#            barre. Deux pièges de QtCharts contournés — la précision compte
#            les chiffres SIGNIFICATIFS (à 0, « 5076 » sortait en « 5e+03 »),
#            et une étiquette posée au-dessus de la barre la plus haute sort
#            de la zone de tracé et disparaît, d'où le placement à
#            l'intérieur. Au-delà de 6 mois affichés les barres sont trop
#            étroites pour rester lisibles : les chiffres sont alors masqués.
#          • Répartition des dépenses : le montant de chaque catégorie passe
#            dans la LÉGENDE (« Alimentation — -320,00 € ») plutôt qu'autour des
#            parts. Le libellé d'une part sert aussi de texte à la légende :
#            y mettre le seul montant faisait disparaître les noms de
#            catégories, et les textes longs se faisaient tronquer. Police de
#            la légende réduite pour que toutes les catégories tiennent.
# 1.19.0 : la ligne récapitulative du débit différé de la carte (« DEBIT
#          DIFFERE N° ...1234 » / « CUMUL DES DEBITS DIFFERES ») n'est plus
#          importée. La banque la met dans le relevé du compte alors que les
#          achats carte y figurent déjà un par un : elle faisait donc doublon.
#          Elle arrivait jusque-là en catégorie « Transaction exclue », donc
#          hors du solde et des dépenses, mais restait visible dans la liste
#          des opérations et gonflait le total affiché en bas de l'onglet.
#          L'import annonce désormais combien de récapitulatifs il a écartés.
# 1.20.0 : deux corrections de saisie.
#          • Les champs de montant acceptent le POINT du pavé numérique
#            autant que la virgule (« 12.50 » = « 12,50 ») — widget partagé
#            MontantSpinBox, utilisé aussi par la boîte « Budget mensuel ».
#          • Changer le TYPE ou le SENS d'une opération déjà enregistrée
#            recalcule sa date de valeur. Un prélèvement saisi par erreur en
#            « Carte bancaire » gardait sinon la date du 4 du mois suivant :
#            l'opération sortait du solde bancaire réel sans rien signaler
#            (cas d'une prime d'assurance, d'où un écart avec la banque).
# 1.21.0 : saisir d'avance ce qui doit être débité (ou encaissé) dans le mois.
#          • Onglet Prévisionnel, bouton « 📅 Générer les échéances du mois » :
#            crée en une fois, pour le mois choisi, les opérations attendues
#            d'après les récurrences. Elles sont enregistrées NON pointées et
#            marquées « prévue » (⏳ dans la liste, filtre dédié) : visibles
#            dans « ce qui est prévu », sans effet sur le solde en banque.
#            L'assistant grise les échéances auxquelles une opération
#            correspond déjà : on peut le relancer sans créer de doublon. Le
#            rapprochement tolère les libellés rallongés par la banque
#            (« SECURIDOM » / « SECURIDOM SAS »), accepte n'importe quel jour du
#            MÊME mois (échéance du 17 payée le 30) mais pas le mois voisin
#            au-delà de 5 jours — sinon le prélèvement du 31 juillet soldait
#            l'échéance du 31 août. Quand deux échéances portent le même nom
#            (« Echeance De Credit » désigne aussi bien la mensualité d'un
#            prêt que sa petite assurance), c'est le montant qui les
#            départage ; à défaut, une SOUS-CATÉGORIE
#            contradictoire suffit (chez le même assureur, « Assurance Auto »
#            et « Assurance Habitation » sont deux contrats). Ce dernier
#            critère n'intervient qu'en dernier recours : la banque réécrit
#            parfois la sous-catégorie d'une opération (« eau » devient
#            « Energie eau, gaz, electricite, fioul ») sans que ce soit une
#            autre opération.
#          • À l'import, une échéance prévue est COMPLÉTÉE par la ligne réelle
#            du relevé (date, montant, libellé d'origine, référence, pointage)
#            au lieu d'être doublonnée — jusqu'à 7 jours d'écart, sur le même
#            montant ou sur un libellé concordant (factures à montant
#            variable). Le libellé et la catégorie choisis sont conservés.
#            Sans cela, une échéance passée un autre jour que prévu faisait
#            deux lignes (incident du 06/08/2026, remboursement Omnishop).
#          • Bilan, nouveau bandeau « 🗓 CE MOIS-CI » : reste à débiter, reste
#            à encaisser et solde prévu au dernier jour du mois. Sa fenêtre
#            part du 1er (une échéance du 5 toujours pas passée reste due),
#            là où le bandeau des 15 jours ne regarde que devant. Ce qui est
#            pointé et passé en est exclu : c'est déjà dans le solde.
#          • Correction du bandeau « CE QUI EST PRÉVU » : il annonçait une
#            seconde fois une échéance déjà encaissée quand la banque avait
#            employé un libellé un peu différent ou payé un autre jour que
#            prévu : des pensions déjà encaissées étaient re-comptées quelques
#            jours plus tard. Les deux bandeaux partagent désormais le
#            rapprochement tolérant de echeances_du_mois.
#          • Nouvelle colonne « prevue » dans transactions : ajoutée
#            automatiquement à l'ouverture des bases antérieures, à 0 — les
#            données existantes ne changent pas.
# 1.22.0 : nouveau nom, et les données ne vivent plus forcément avec le
#          programme.
#          • L'application s'appelle désormais « Pécule ». L'ancien nom,
#            « Comptes et Budget », désignait déjà au moins trois autres
#            logiciels : impossible de se faire trouver sur Internet avec.
#            L'exécutable devient Pecule.exe, l'archive Pecule-X.Y.Z-win64.zip.
#          • comptes.db et le dossier des sauvegardes peuvent maintenant vivre
#            AILLEURS que dans le dossier du programme — voir _data_dir().
#            Règle : s'il existe déjà un comptes.db à côté de l'application,
#            c'est lui qui sert et rien ne change ; sinon les données vont
#            dans %LOCALAPPDATA%\Pecule. Les installations existantes et
#            Scoop gardent donc exactement le comportement d'avant, sans
#            migration. Ce qui change, c'est qu'une installation neuve survit
#            désormais aux mises à jour d'un gestionnaire de paquets : Winget
#            effaçait la base à chaque montée de version.
#            La notice affiche le chemin réellement utilisé.
#          • Fondation des « alias de libellés » : une correspondance
#            « ce qu'écrit la banque → le nom que je veux voir », rangée dans
#            les réglages de la base (get/set_alias_libelles) et appliquée par
#            clean_libelle. Posée au bon endroit pour que l'ancien et le
#            nouveau libellé désignent la même opération à l'import, donc sans
#            créer de doublon. AUCUNE INTERFACE pour l'instant : la table est
#            lue au démarrage mais rien ne permet encore de la remplir depuis
#            l'application.
# 1.22.1 : le logo et l'icône passent du dollar à l'euro.
#          • Le sac d'argent portait un $, pour une application française qui
#            compte en euros. Corrigé dans docs/media/logo.png et Budget.ico.
#          • L'icône ne contenait qu'une image 256×256, que Windows réduisait
#            lui-même pour la barre des tâches — d'où un rendu mou aux petites
#            tailles. Elle embarque désormais 16, 24, 32, 48, 64, 128 et 256.
#          Aucun changement de fonctionnement.
# 1.23.0 : import des fichiers QIF, pour reprendre l'historique d'un autre
#          logiciel de comptes (Microsoft Money, Quicken, GnuCash, HomeBank…).
#          • Le QIF est traduit en lignes de relevé puis confié à l'import CSV
#            existant (import_csv_text) : détection des doublons, règles de
#            catégorisation, pointage automatique et rattachement des échéances
#            prévues s'appliquent sans code en double.
#          • Dates et montants reconnus qu'ils soient européens ou américains.
#            L'ordre jour/mois se décide sur l'ensemble du fichier, pas ligne à
#            ligne ; un séparateur unique suivi de trois chiffres est un
#            séparateur de milliers (aucun relevé n'a trois décimales).
#          • Un fichier contenant plusieurs comptes est REFUSÉ sans rien
#            enregistrer : Pécule suit un seul compte par base, les mélanger
#            fausserait solde, budget et prévisionnel.
#          • Un virement vers un autre compte (« [Livret A] ») est noté en
#            information au lieu d'être rangé dans une catégorie de dépense.
#            Une opération ventilée est reprise pour son montant total avec sa
#            première catégorie.
#          • Le bouton « 📥 Importer CSV » devient « 📥 Importer un relevé » et
#            accepte les deux formats, au clic comme au glisser-déposer.
# 1.23.1 : le filtre « Non pointées » ne s’arrête plus au mois affiché.
#          • Il répond à la question « que me reste-t-il à pointer ? », et
#            cette réponse ne dépend pas de la période choisie en haut de la
#            fenêtre : une opération oubliée en juillet apparaît même si
#            l’écran est sur août. Le compteur de droite le rappelle en
#            affichant « toutes périodes ».
#          • Les autres choix (Pointées, Échéances prévues) restent bornés à
#            la période affichée.
#          • Les deux fichiers .bat du projet lancent et construisent avec
#            « py », le lanceur officiel de Windows, au lieu de « python » ou
#            d’un chemin écrit en dur : plusieurs Python coexistent souvent sur
#            une même machine, avec des bibliothèques différentes, et l’exe
#            doit embarquer celles que les tests ont vérifiées.
# 1.23.2 : la fenêtre tient désormais dans la moitié d’un écran.
#          • Windows ne peut pas réduire une fenêtre en dessous de la
#            largeur minimale que l’application réclame. Pécule en
#            exigeait 1721 pixels : lors d’un partage d’écran entre deux
#            fenêtres, elle débordait de 441 pixels sur sa voisine. Elle
#            descend maintenant à 1082 pixels, plafond fixé par l’onglet
#            Prévisionnel.
#          • Ce n’étaient ni les tableaux ni les graphiques qui imposaient
#            cette largeur, mais des textes alignés sur une ligne rigide.
#            Les titres des bandeaux du Bilan, leurs textes de détail et
#            les libellés des tuiles peuvent maintenant se replier sur
#            deux lignes.
#          • Les filtres des Opérations passent par une disposition « en
#            flux » : une seule ligne quand la fenêtre est large, deux
#            quand elle est étroite. Chaque étiquette reste collée à sa
#            liste déroulante, et le compteur reste à droite, hors du flux.
#          • La hauteur minimale reste de 984 pixels : un quart d’écran
#            déborderait encore verticalement.
# 1.24.0 : plusieurs comptes bancaires dans la même application.
#          • Une liste « Compte affiché » apparaît en haut du menu de
#            gauche dès qu’il existe au moins deux comptes. Le compte
#            choisi commande tout l’écran : bilan, opérations, budget,
#            prévisionnel, rapport et recherche. Qui n’a qu’un compte ne
#            voit aucun changement — la liste reste cachée.
#          • Un bouton « Mes comptes » permet d’en ajouter, d’en renommer
#            et d’en supprimer. Supprimer un compte efface ses opérations,
#            ses budgets et ses récurrences ; le dernier compte ne peut
#            pas être supprimé.
#          • Chaque compte a ses propres opérations, budgets, récurrences
#            et son propre solde de départ. Les règles automatiques, les
#            catégories, les sous-catégories et les libellés harmonisés
#            restent communs : une règle écrite une fois sert partout.
#          • Les bases existantes sont reprises telles quelles : tout est
#            rattaché à un compte « Compte courant » créé au premier
#            lancement, qui hérite du solde et de la date de départ
#            enregistrés. Rien n’est perdu, rien ne change à l’écran.
#          • L’export JSON emporte désormais tous les comptes, et la
#            restauration les recrée. Un export écrit par une version
#            antérieure reste lisible : ses opérations rejoignent le
#            compte affiché.
# 1.25.0 : archivage des opérations anciennes.
#          • Un bouton « Archiver » met de côté les opérations antérieures
#            à une date, sur un compte ou sur tous à la fois. La date
#            proposée est la fin de la dernière année entièrement plus
#            vieille que trois ans, pour que les années restent entières
#            et donc comparables.
#          • Rien n'est supprimé : les opérations archivées restent dans
#            vos données. Elles sortent seulement des listes, des
#            graphiques, des périodes proposées et des outils
#            (harmonisation, doublons, recherche). Une case « Voir les
#            archives » apparaît en haut dès qu'il y en a, et le bouton
#            « Tout rétablir » les remet à la vue.
#          • Le solde ne change pas d'un centime : le total des opérations
#            archivées rejoint le solde de départ, qui se décale au
#            lendemain de la coupure — comme une banque qui ouvre un
#            relevé sur un solde reporté.
# 1.25.1 : le menu de gauche se lit enfin d'un coup d'œil.
#          • Quinze boutons se suivaient sans rien pour les distinguer,
#            séparés par de simples traits qui ne disaient pas ce qu'ils
#            séparaient. Ils sont maintenant rangés par intention, chaque
#            groupe annoncé par son intitulé et souligné d'un filet :
#            Compte, Saisie, Consulter, Mettre au propre, Mes données,
#            Réglages, Aide.
#          • « Rechercher » et « Rapport mensuel » ont rejoint le groupe
#            « Consulter », où on les cherche naturellement ; ils étaient
#            perdus au milieu des outils de nettoyage et des exports.
#          • Les boutons ont un contour et s'éclairent au survol : on voit
#            où l'on pointe.
#          • Le groupe « Compte » disparaît entièrement quand il n'y a
#            qu'un seul compte, comme le faisait déjà son sélecteur.
#          • Ni la largeur (1082 px hors comptes) ni la hauteur minimale
#            de la fenêtre ne changent.
# 1.25.2 : la liste des périodes se lit enfin.
#          • Elle alignait toutes les années, puis tous les mois à la
#            file : avec quatre années d'historique, cela faisait quatre
#            lignes puis quarante-cinq mois d'affilée, sans rien pour
#            savoir où une année finissait.
#          • Chaque année est maintenant suivie de ses propres mois. Elle
#            ouvre son groupe en gras, ses mois sont décalés dessous.
# 1.25.3 : les années passées restent repliées.
#          • Grouper les mois sous leur année n'avait pas raccourci la
#            liste : elle comptait toujours cinquante entrées. Seules
#            l'année en cours et l'année choisie montrent désormais leurs
#            mois ; les autres n'affichent que leur ligne « Année … ».
#            Quatorze entrées au lieu de cinquante.
#          • Choisir une année passée ouvre ses mois au passage : rien
#            n'est hors de portée, tout tient à l'écran.
# 1.26.0 : import des relevés au format OFX.
#          • Les banques proposent le relevé en plusieurs formats — la
#            BPCE offre CSV, PDF, QIF et OFX. Pécule lisait le CSV et le
#            QIF ; il lit désormais l'OFX (et sa variante .qfx), soit
#            trois des quatre. Même bouton, même glisser-déposer.
#          • Les deux versions du format sont acceptées : la 1.x, écrite
#            en SGML, où les balises simples ne sont pas refermées, et la
#            2.x, qui est du vrai XML.
#          • Comme le QIF, l'OFX est traduit en lignes de relevé puis
#            confié à l'import CSV : détection des doublons, règles,
#            pointage automatique et rattachement des échéances prévues
#            sont partagés, sans seconde mécanique à maintenir.
#          • Le type d'opération (prélèvement, virement, prêt, frais
#            bancaires…) est déduit du libellé, l'OFX ne le transportant
#            pas. Les motifs sont cherchés comme des mots entiers : sans
#            cela « ASSURANCE RETRAITE » partait en retrait d'espèces.
#            Une somme reçue n'est jamais rangée en paiement par carte —
#            un « CB AMAZON » créditeur est un remboursement.
#          • Le relevé de la carte à débit différé est reconnu comme tel :
#            ses achats prennent pour date de valeur le 4 du mois qui suit
#            la FIN du relevé, jour du prélèvement groupé. S'appuyer sur
#            la date de chaque achat aurait été faux pour ceux de la fin
#            du mois précédent, comptabilisés après la clôture.
#          • Chaque opération garde l'identifiant unique que lui donne la
#            banque (FITID) : un relevé réimporté par erreur ne crée aucun
#            doublon, même si les libellés ont été renommés entre-temps.
#          • Le compte rendu d'import ne montre plus de rectangle noir à la
#            ligne du débit différé : le pictogramme de carte bancaire ne
#            fait pas partie de Segoe UI, la police des boîtes de dialogue.
#            La ligne est désormais en texte seul. Les symboles des lignes
#            voisines (✔, ⏳, ⚠) sont bien dans la police et restent.
#          • Correction : pointer une échéance saisie d'avance la CONFIRME.
#            Elle gardait jusqu'ici les deux étiquettes à la fois, « prévue »
#            et « pointée ». Sans conséquence sur le solde — qui ne regarde
#            que le pointage — mais l'opération restait affichée comme une
#            prévision alors qu'elle était passée, et se trouvait écartée des
#            échéances à rattacher au prochain import : un doublon ne tenait
#            plus qu'aux filets d'identité. Dépointer ne rend pas son statut
#            de prévision à l'opération : rien ne permettrait de deviner
#            qu'elle avait été saisie d'avance.
# 1.27.0 : masquer les catégories qu'on n'utilise pas.
#          • Les 17 catégories livrées d'origine étaient proposées à chaque
#            saisie, même à qui n'a ni animaux, ni enfants, ni épargne. Le
#            bouton « Catégories proposées… », sous la liste de l'onglet
#            Catégories, permet de décocher celles dont on ne se sert pas :
#            elles disparaissent des menus déroulants.
#          • Masquer n'efface RIEN — ni catégorie, ni opération. C'est un
#            filtre d'affichage, et recocher la case la fait revenir.
#          • Deux garde-fous, appliqués à la LECTURE de la liste pour qu'elle
#            se répare toute seule : une catégorie portée par au moins une
#            opération reste proposée même si elle a été masquée (sans quoi
#            l'opération ne pourrait plus être reclassée sous son propre
#            libellé, et un import ressusciterait une catégorie invisible) ;
#            « Non classé » et « Transaction exclue » ne sont jamais
#            masquables, elles font marcher le logiciel.
#          • Le réglage est commun à tous les comptes, comme les catégories.
#          • Les boutons des boîtes de dialogue parlent enfin français :
#            « Annuler » au lieu de « Cancel », « Oui / Non » au lieu de
#            « Yes / No », « Enregistrer », « Fermer », « Appliquer »… Ces
#            libellés ne viennent pas de notre code, c'est Qt qui les
#            fabrique : on charge donc SES traductions (`qtbase_fr.qm`, livré
#            avec PySide6) plutôt que de renommer les boutons un par un — ce
#            qui aurait laissé de côté les questions Oui/Non et les fenêtres
#            de choix de fichier.
# 1.28.0 : plafond d'encours carte — un repère chiffré, en rouge quand il est
#          dépassé.
#          • Nouveau réglage « Plafond d'encours carte » dans Paramètres :
#            le montant que l'encours de la carte ne devrait pas dépasser
#            sur un mois. Quand le « Total des achats à débiter » du bandeau
#            Encours le dépasse, le chiffre passe en rouge et le détail dit
#            de combien ; en dessous, il annonce ce qu'il reste à dépenser.
#          • C'est le total qui est comparé, pas les deux chiffres de gauche :
#            eux ne sont que des morceaux du même lot (ce que la banque a déjà
#            rattaché au prélèvement, et ce qu'elle n'a pas encore intégré).
#          • Zéro = pas de plafond, et le bandeau reste exactement comme avant.
#          • Le réglage est commun à tous les comptes et vit dans la table
#            `settings` : aucune modification de la structure de la base, donc
#            aucun risque pour les données existantes.
# 1.29.0 : le sélecteur de période coupé en deux — « ‹ année mois › ».
#          • La barre du haut ne présente plus une liste unique où les mois se
#            rangeaient sous leur année : un menu pour l'année, un pour le
#            mois, encadrés de deux flèches qui reculent ou avancent d'un cran
#            à échelle constante (un mois reste un mois, une année une année).
#          • Les flèches se grisent en bout de course, et le menu des mois se
#            grise sur « Toute la période », qui est à cheval sur les années.
#            Changer d'année garde le mois affiché s'il existe là-bas.
#          • Même sélecteur que pv-dashboard et Recharges VE : les trois
#            applications se manœuvrent désormais pareil.
#          • Les valeurs internes (« all », « 2026 », « 2026-09 ») n'ont pas
#            bougé : aucune vue n'a été touchée, le filtrage est identique.
#            Le mode « Date » et la case « Voir les archives » non plus.
# 1.30.0 : le bandeau Encours carte dit ce qui reste vraiment, et ce qu'ont
#          donne les mois ecoules.
#          - Nouveau chiffre « Reste pour la carte » : le solde que le compte
#            aura a la fin du mois, tout paye, moins les achats deja engages
#            sur la carte. Vert s'il reste quelque chose, rouge s'il manque.
#          - Le PLAFOND d'encours carte est RETIRE, du bandeau comme des
#            Parametres. Un repere fixe pouvait annoncer « il reste 250 € »
#            pendant que le bandeau voisin prevoyait un solde negatif en fin
#            de mois : les deux bandeaux se contredisaient. Le calcul part
#            desormais des mouvements reels du mois. L'ancienne valeur reste
#            dans la table `settings`, simplement inutilisee : aucune donnee
#            n'est effacee.
#          - Le bandeau suit la periode choisie en haut : sur un mois passe il
#            montre l'encours de ce mois-la, ce qu'il restait, et la date a
#            laquelle il a ete preleve ; les deux chiffres du prochain
#            prelevement s'effacent. Sur une annee ou « Toutes periodes », il
#            reste au mois en cours — un encours ne se juge qu'au mois.
#          - Le verdict du mois ecoule est rappele en clair (« aout 2026 :
#            900,00 € depenses a la carte, il a MANQUE 800,00 € une fois tout
#            paye ») et bascule seul au changement de mois.
#          - A partir du 10 du mois, une estimation de fin de mois. Avant le
#            10, rien : une grosse course en debut de mois fausse tout.
#            (Une seconde ligne a montre un temps ce qui restait sur les six
#            derniers mois ; retiree le meme jour, le graphique douze mois
#            disant la meme tendance en mieux.)
#          - Les achats du mois se comptent sur la DATE D'ACHAT : c'est le
#            mois ou l'on depense qui est juge, pas celui ou la banque
#            preleve.
#          - Nouvelle ligne sous les tuiles : LE JOUR ou le compte passera
#            sous zero, le montant a ce moment-la, l'operation qui fait
#            basculer, et le point le plus bas. Rouge s'il plonge, vert s'il
#            tient. Horizon de 45 jours : assez pour couvrir le prelevement
#            carte du mois suivant et la remontee des pensions derriere. Un
#            total de fin de mois ne dit pas QUAND on plonge, or le creux
#            vient du calendrier (lot carte le 4-5, pensions le 7 et le 9).
#          - CARTES SANS DEBIT DIFFERE : le bandeau Encours s'efface
#            entierement. Sur une carte a debit immediat l'achat sort le jour
#            meme : il n'y a rien « a debiter », et retrancher ces achats du
#            solde de fin de mois les comptait DEUX FOIS (500 € annonces la ou
#            il en restait 750). Reconnu sans reglage, a la trace laissee dans
#            les donnees : une operation carte dont la date de valeur depasse
#            la date d'achat. La saisie manuelle ne decale plus la date de
#            valeur non plus, sauf si le compte montre deja du differe.
#          - Le Bilan DEFILE : sa hauteur minimale imposait 1087 px a la
#            fenetre, et davantage a chaque bandeau ajoute ; en dessous, Qt
#            comprimait et les libelles des panneaux du bas se chevauchaient.
#            La fenetre descend maintenant a 811 px sans rien ecraser.
#          - Vocabulaire unifie : les deux bandeaux de projection portent les
#            memes intitules (« A debiter (hors carte) », « A encaisser »),
#            seule la date du « Solde au ... » disant l'horizon. Quatre
#            formulations proches faisaient croire a quatre chiffres.
#          - Le taux d'epargne s'ecrit « -10,6 % » : il etait le seul chiffre
#            de l'application a garder le point decimal anglais.
#          - BANDEAU DE VERDICT en tete du Bilan : la reponse en une phrase a
#            « est-ce que je passe le mois ? » — ou le compte finit, a partir
#            de quand il est negatif, l'operation qui fait basculer, et le
#            point le plus bas. Vert quand le compte tient. Il parle toujours
#            du mois EN COURS, meme si l'on consulte un mois passe.
#          - Le bandeau « Ce qui est prevu » (15 jours) est RETIRE : son
#            « solde au 22 » etait un jalon arbitraire la ou le verdict donne
#            le pire moment. Ses deux apports — les prochaines echeances
#            nommees et les operations carte en cours — sont repris dans le
#            bandeau « Ce mois-ci », qui reste seul. Un bloc de moins a
#            l'ecran, aucun chiffre perdu.
#          - Le graphique montre TOUJOURS DOUZE MOIS, quelle que soit la
#            periode : sur un mois affiche, il ne dessinait qu'une barre, un
#            quart de l'ecran pour un chiffre donne six fois ailleurs. La
#            periode deplace la fenetre au lieu de la reduire (un mois : les
#            douze qui s'achevent sur lui ; une annee : ses douze mois ;
#            toutes periodes : les douze derniers). Repli sur les derniers
#            mois connus si la fenetre choisie est vide.
#          - Les bornes passent dans le TITRE du cadre (« Evolution sur 12
#            mois — OCT 2025 -> SEP 2026 ») : sur douze colonnes, l'axe n'a
#            la place que du mois, et Qt tronquait « Oct 25 » en « Oc... ».
#          - QUATRE TUILES au lieu de six. « Revenus » et « Depenses »
#            repetaient le mouvement net, dont ils sont les deux moities :
#            ils passent en sous-titre de « Mouvement du mois » (« 3 000,00 €
#            entres (5) - 3 300,00 € sortis (46) »), aucun chiffre perdu.
#          - « Solde pointe » devient « Pointe sur la periode » : ce n'est pas
#            un solde mais la somme des operations pointees de la periode
#            affichee, et son nom le faisait confondre avec le solde reel
#            juste a cote, pour une valeur souvent voisine.
#          - LISIBILITE DES TEXTES GRIS : les sous-titres des tuiles
#            passent de #999 a #555 et de 8 a 9 points (contraste 2,8:1 ->
#            7,5:1, le minimum lisible etant 4,5:1). Meme correction pour les
#            pourcentages des listes du Bilan, pour la date de valeur de la
#            liste des operations, et pour les lignes pointees, qui restent
#            distinctes du texte normal sans etre penibles a lire — sur une
#            base tenue a jour, elles sont l'immense majorite des lignes.
# 1.30.1 : « Reste pour la carte » ne descend plus sous zero. Quand le mois
#          se termine deja dans le rouge, la reponse a « combien puis-je encore
#          mettre sur la carte ? » est 0,00 € (en rouge), pas un montant
#          negatif : ce qui MANQUE est une autre question, deja repondue dans
#          le detail a droite du bandeau.
# 1.30.2 : le BUDGET compte a la date d'ACHAT, plus a la date de valeur.
#          Sur une carte a debit differe, tout le lot du mois part le 4 du
#          mois suivant : les achats d'aout faisaient donc deborder les
#          budgets de septembre. Le 07/09/2026, le bandeau du Bilan annoncait
#          « Restaurants & Sorties 147 % » et « Shopping 104 % » pour un mois
#          ou rien n'avait ete depense dans ces deux categories. L'onglet
#          Budget et le bandeau d'alerte ignorent desormais le selecteur
#          « Date » : un budget repond a « qu'ai-je depense ? », pas a « qu'a
#          preleve la banque ? ». Bilan, Operations et Categories, qui
#          regardent le solde, continuent de le suivre.
# 1.30.3 : le bandeau « Budget depasse » suit la PERIODE choisie. Il ne
#          parlait que du mois en cours : choisir « Aout 2026 » montre
#          desormais ce qui a ete depasse en aout, et le bandeau le dit
#          (« Budget depasse en aout 2026 », « Tout pres du budget »). Une
#          annee ou « Toutes periodes » le ramenent au mois en cours — un
#          budget mensuel ne se juge qu'au mois. Meme regle que le bandeau
#          Encours carte, dont il reprend le mecanisme.
# 1.30.4 : TOUS les bandeaux du Bilan suivent le mois choisi. Le verdict et
#          le bandeau vert restaient sur le mois en cours ; ils suivent
#          maintenant le selecteur, comme l'Encours carte et l'alerte budget.
#          Un mois clos se raconte au passe — « Aout 2026 : le compte a fini
#          le mois a 100,00 EUR. Au plus bas : -300,00 EUR le 01/08/2026 »,
#          « AOUT 2026 - ce qui est passe » avec « Debite » et « Encaisse » —
#          un mois a venir annonce ce qui est deja prevu, et une annee ou
#          « Toutes periodes » ramenent au mois en cours.
# 1.30.5 : la tuile « Mouvement du mois » s'appelle « Mouvement de l'annee »
#          sur une annee et « Mouvement - toutes periodes » sur tout
#          l'historique. Elle suivait deja la periode pour son chiffre ; seul
#          son titre parlait encore du mois, ce que son propre sous-titre
#          dementait. La notice dit desormais lesquelles des quatre tuiles
#          suivent la periode (trois) et pourquoi le solde bancaire reel,
#          lui, reste au jour d'aujourd'hui.
# 1.30.6 : la tuile « Pointe sur la periode » devient « Mouvement pointe ».
#          Son ancien nom disait OU l'on regarde, pas CE QU'ON additionne :
#          la somme des operations que la banque a confirmees. Le nouveau se
#          lit en face de « Mouvement du mois » juste a cote — memes chiffres
#          quand tout le mois est pointe, l'ecart etant ce qui n'est pas
#          encore passe en banque. La periode passe dans le sous-titre
#          (« 34 operation(s) pointee(s) - Septembre 2026 »), rien n'est
#          perdu. Elle s'appelait « Solde pointe » jusqu'a la 1.30.0.
# 1.30.7 : l'onglet Categories dit a quelle date il compte. Il suit le
#          selecteur « Date » tandis que le Budget compte a la date d'achat :
#          les deux affichaient 248,93 EUR et 0,00 EUR pour le meme Shopping
#          de septembre, sans rien pour l'expliquer. Une ligne sous le tableau
#          nomme la date utilisee, et ne previent de l'ecart avec le Budget
#          que si le compte montre du debit differe. La detection
#          (carte_a_debit_differe) passe du Bilan dans utils.py, les deux
#          ecrans s'en servent.
# 1.31.0 : les trois obstacles du premier relevé, relevés en se mettant dans
#          la peau d'un nouvel utilisateur (import joué pour dix formats de
#          banques françaises).
#          1. Un relevé sans colonne « Pointage » — la plupart des banques —
#             arrivait entierement NON pointe : le « Solde bancaire reel » du
#             Bilan restait fige sur le solde de depart apres l'import (1 500
#             EUR au lieu de 2 500,00 EUR sur un relevé Credit Agricole
#             d'essai), et il fallait pointer chaque ligne a la main. Faute
#             de colonne, tout est desormais pointe, comme deja pour l'OFX ;
#             quand la colonne existe (BPCE), son indication fait toujours
#             foi et une ligne « en attente » reste non pointee.
#          2. Les motifs integres (« carrefour » -> Alimentation) ne
#             servaient qu'au bouton « Harmoniser » : le premier relevé d'un
#             nouvel utilisateur, sans regle ni historique, arrivait a 100 %
#             en « Non classe ». Ils s'appliquent maintenant a l'import, en
#             DERNIER recours — la categorie de la banque, les regles de
#             l'utilisateur et l'habitude du libelle passent avant.
#          3. Un import qui ne lit rien annoncait « 0 operation importee »
#             sans un mot d'explication (cas des dates en 2026-09-05), et un
#             fichier non reconnu ne disait que « En-tete CSV introuvable ».
#             diagnostiquer_releve() nomme la cause — separateur virgule,
#             colonnes mal nommees (Boursorama, Revolut), dates hors du
#             format JJ/MM/AAAA — et dit la manoeuvre a faire dans le
#             tableur.
# 1.32.0 : la suite de l'audit du nouvel utilisateur — six obstacles qui ne
#          bloquaient pas l'import, mais l'usage.
#          - Date de départ : le 1er janvier de l'ANNEE EN COURS remplace le
#            « 2025-01-01 » figé dans le code (bases neuves seulement ; une
#            base déjà réglée n'est jamais touchée).
#          - Deux bandeaux sur le Bilan : « solde de départ non renseigné »
#            (l'invite du premier lancement ne revenait plus une fois fermée,
#            et valider le formulaire sans y toucher enregistrait 0 EUR pour
#            toujours — une confirmation le demande maintenant), et
#            « N opérations antérieures à la date de départ », dont le total
#            sortait du solde sans un mot.
#          - Pointage EN MASSE : la liste passe en sélection multiple ; barre
#            d'espace ou clic droit pour pointer/dépointer d'un coup. Suppr
#            porte aussi sur toute la sélection. Un an d'historique demandait
#            jusque-là plusieurs centaines de clics.
#          - Le menu de gauche défile : ses seize boutons fixaient à eux seuls
#            la hauteur minimale de la fenêtre à 754 px (mesuré), trop pour un
#            portable 1366 x 768. Elle descend à 383 px.
#          - Une seule fenêtre à la fois sur une même base (QLockFile) : deux
#            instances se marchaient dessus, « database is locked » reproduit.
#          - Glisser-déposer : un .xlsx, un .pdf ou un .json déposé était
#            ignoré en silence ; un message dit maintenant quoi en faire.
#          - Le champ Catégorie s'écrit librement (créer « Animaux » marchait
#            déjà) : infobulle et notice le disent enfin.
# 1.33.0 : la mise a jour, examinee de bout en bout (quatre chemins joues :
#          base ancienne migree, retour a une version anterieure, contenu
#          reel des archives publiees, Scoop).
#          - << J'ai mis a jour et l'application est VIDE >> : le nouvel exe
#            lance depuis un autre dossier (Telechargements) ne trouve pas de
#            comptes.db a cote de lui et en ouvre un neuf. Rien n'est perdu,
#            mais rien ne le disait. Une base vide affiche desormais ou elle
#            se trouve et propose de REPRENDRE un comptes.db existant : il est
#            copie, l'original n'est pas touche. Bouton de secours
#            << Reprendre un fichier >>, visible tant que l'installation est
#            vide. Database.est_vide() et Database.rouvrir() en dessous.
#          - Correctif du verrou d'instance unique introduit en 1.32.0 : avec
#            setStaleLockTime(0), un pecule.lock recopie avec le dossier
#            (mise a jour, cle USB) venait d'une AUTRE machine — Qt ne pouvait
#            pas savoir si son processus vivait encore et l'aurait respecte
#            pour toujours, interdisant tout demarrage. Delai porte a 30 s ;
#            sur cette machine c'est le PID qui tranche (verifie par un test),
#            donc la protection contre la double fenetre est intacte.
#            outils/faire_archive.py retire un pecule.lock d'essai du zip.
#          - Lisez-moi et notice : l'archive ne contenant NI comptes.db NI le
#            dossier sauvegardes (verifie sur les trois zips publies), la
#            decompresser par-dessus l'installation ne peut rien ecraser.
#            L'avertissement en capitales disait le contraire ; remplace par
#            ce qu'il faut vraiment eviter, et par la marche a suivre quand
#            l'application s'ouvre vide.
# 1.33.1 : la sauvegarde automatique quotidienne ne se supprimait plus
#          elle-meme. La rotation gardait les 10 fichiers les plus recents en
#          triant par NOM, sur tout ce qui commence par « comptes- » : une
#          copie manuelle « comptes-avant-quelque-chose.db » se classait donc
#          APRES les sauvegardes datees (« a » vient apres « 2 »). Dix copies
#          de ce genre suffisaient a faire supprimer, a chaque lancement, la
#          sauvegarde du jour qui venait d'etre creee — plus aucune sauvegarde
#          automatique, sans un mot. Constate sur une vraie installation :
#          aucune depuis le 3 septembre. La rotation ne regarde plus que les
#          noms dates (comptes-AAAA-MM-JJ.db) ; les copies faites a la main
#          ne sont ni comptees ni supprimees.
# 1.34.0 : << Votre avis >>. Les utilisateurs ne remontaient rien : le seul
#          canal etait un ticket GitHub, qui exige un compte.
#          - Bouton << Votre avis >> (rubrique Aide) : ouvre dans le
#            navigateur un court questionnaire en ligne (Microsoft Forms), sans
#            compte a creer, et copie au passage la version de Pecule et de
#            Windows, a coller dans la question prevue. L'application
#            n'envoie toujours rien elle-meme.
#          - Une seule invitation a le remplir, deux semaines apres le premier
#            lancement et seulement si des operations sont enregistrees ;
#            << Non merci >> ne revient jamais. Ses deux reglages portent le
#            prefixe _meta_ pour ne pas rajeunir l'horodatage des reglages
#            synchronises.
#          - Notice : le tableau des boutons liste enfin << Reprendre un
#            fichier >> et << Votre avis >>.
# 1.35.0 : un installeur Windows, en plus du .zip.
#          - Pecule-Setup-1.35.0.exe (Inno Setup, outils/pecule.iss) :
#            installation sans droits administrateur dans
#            %LOCALAPPDATA%\Programs\Pecule, raccourci dans le menu Demarrer,
#            desinstallation depuis les Parametres de Windows. Il ne livre que
#            le programme : les donnees restent dans %LOCALAPPDATA%\Pecule,
#            que ni la mise a jour ni la desinstallation ne touchent. Si Pecule
#            est ouvert, il demande de le fermer au lieu de le fermer de force.
#            Le .zip reste publie : Scoop et Winget le telechargent.
#          - Bilan : le bandeau << operations anterieures a la date de depart >>
#            compare la date de valeur, comme le calcul du solde. Il signalait
#            a tort les achats carte debites apres cette date (typiquement ceux
#            de decembre, apres un archivage au 31/12), et son conseil --
#            reculer la date de depart -- les aurait comptes deux fois.
# 1.35.1 : retour du logo precedent (sac d'argent et jeton euro), celui que
#          l'auteur prefere. Budget.ico et docs/media/logo.png reprennent leur
#          etat du commit b01cf1a : l'exe, l'installeur, les raccourcis et le
#          site portent de nouveau ce dessin. Rien d'autre ne change.
# 1.36.0 : bouton << Mise a jour >> (rubrique Aide), sans aucun acces reseau.
#          - Pecule ne se connecte a rien : il ne peut donc pas decouvrir seul
#            qu'une nouvelle version existe. Le bouton affiche la version
#            installee et ouvre dans le navigateur, a la demande, la page de la
#            derniere version ou son installeur. C'est l'utilisateur qui
#            compare les numeros.
#          - Test garde-fou : aucun module ne doit importer de bibliotheque de
#            communication reseau (promesse de la page de confidentialite).
#          - Notice (rubrique 9) et Lisez-moi : lien direct vers l'installeur,
#            .../releases/latest/download/Pecule-Setup.exe, qui mene toujours a
#            la derniere version. L'installeur porte desormais ce nom fixe.
# 1.37.0 : premier lancement repense, et recapitulatif de tous les comptes.
#          - Accueil d'une base vide : bouton << Importer mon premier releve >>.
#            Apres l'import, une seule question -- le solde du compte au jour
#            de la derniere operation du releve -- et Pecule regle seul la date
#            et le solde de depart. Demander ce solde AVANT l'import poussait a
#            y mettre le solde du jour : tout l'historique importe ensuite
#            tombait avant la date de depart et sortait du solde.
#          - Operations anterieures a la date de depart : apres un import, et
#            par le lien du bandeau du Bilan, Pecule propose de reculer la
#            date en calculant le solde de depart qui laisse le solde du jour
#            inchange.
#          - Bouton << Tous les comptes >> (sous la liste des comptes, des
#            qu'il y en a deux) : solde en banque, non pointe, solde comptable
#            et date du dernier pointage de chaque compte, puis le total.
#          - Archivage : archiver une operation pointee datee avant la date de
#            depart la faisait entrer dans le solde, et une coupure anterieure
#            au depart faisait << reprendre >> le compte trop tot. Corrige.
#          - Barre de periode : apres le premier import, elle se place sur le
#            mois en cours au lieu de << Toutes periodes >>.
# 1.38.0 : saisie plus sure, sauvegardes renforcees, couleurs harmonisees.
#          - Saisie : numero de cheque ; bouton << Enregistrer et nouvelle >>
#            (Ctrl+Entree) ; confirmation quand une recette part en depense ;
#            montants << 1.234,56 >> compris partout.
#          - Sauvegarde externe (cle USB, disque), verifiee ; sauvegardes
#            automatiques sur un an ; Exporter / Restaurer (JSON) passent
#            dans Parametres, partie Avance, et Restaurer n'ecrase plus des
#            reglages plus recents.
#          - Import : releve du Credit Agricole corrige ; un meme releve peut
#            etre importe dans deux comptes ; un CSV sans colonne de montant
#            est refuse avec un message clair.
#          - Compte neuf : la date du jour proposee comme depart, et la
#            question du solde reposee tant qu'il manque.
#          - Epargne hors depenses ; remboursements deduits des budgets.
#          - Previsionnel et echeances : un debit reporte ne paie plus deux
#            echeances ; << Pre-remplir >> ne propose que ce qui passe encore.
#          - Barre de periode : bouton << Ce mois-ci >> et raccourcis clavier.
#          - Theme clair impose meme sous un Windows en mode sombre ; couleurs
#            lisibles, identiques dans les trois applications de l'auteur ;
#            fond du Bilan en creme, cartes en ivoire.
# 1.39.0 : Pecule suit chaque banque, pas seulement celle de l'auteur.
#          - Debit differe reconnu sur plusieurs achats (un decalage de
#            week-end ne suffit plus) ; date de debit proposee d'apres les
#            achats carte passes du compte (jour habituel, fin de mois...).
#          - Carte a debit immediat : echeances et Bilan ne reportent plus
#            les achats au mois suivant.
#          - Import QIF sans pointage : operations pointees ; import CSV :
#            dates << 5/9/2026 >> lues, dates illisibles signalees.
#          - Classement automatique plus prudent ; << Revenus >> reserve aux
#            rentrees d'argent.
#          - Notice : plus de cas particulier presente comme une regle ;
#            montants d'exemple arrondis.
# 1.39.1 : Messages d'erreur dits en francais (fichier ouvert dans un autre
#          programme, disque plein, base occupee...) au lieu du texte technique
#          en anglais.
# 1.39.2 : Rappel de sauvegarde externe : au-dela de 30 jours sans copie sur
#          cle USB, un bandeau du Bilan le rappelle, avec un lien qui lance la
#          sauvegarde.
# 1.40.0 : - Operations : clic droit << Changer la categorie de ces N
#            operations... >> pour reclasser toute une selection d'un coup.
#          - Operations : bouton << Exporter >> : les lignes affichees (filtres
#            et tri compris) dans un fichier CSV qui s'ouvre dans Excel.
#          - Operations : une suppression s'annule (bandeau << Annuler la
#            suppression >>).
#          - Bilan : courbe du solde en fin de mois sur douze mois, constate
#            en trait plein, prevu en pointilles.
# 1.40.1 : Confirmations de << Votre avis >> et << Mise a jour >> dans le vert
#          commun aux trois applications.
# 1.40.2 : Les messages accordent avec le nombre (<< 1 operation importee >>,
#          << 3 operations importees >>) au lieu de << operation(s) >>.
# 1.40.3 : Relecture de design de tous les ecrans. Categories ecrites en noir
#          avec une pastille de couleur ; dates et montants jamais coupes a
#          1280 px ; << Garder >> par defaut avant une suppression et
#          << Enregistrer >> au lieu de << OK >> ; montants insecables ; periode
#          grisee la ou elle ne sert pas ; phrases quand un tableau est vide ;
#          vraies cases a cocher ; couleurs de la charte ; axes des graphiques
#          en euros ; menu raccourci (<< Mettre au propre... >>, compte au bout
#          des onglets) ; bandeau Encours carte allege (detail au survol).
# 1.40.4 : Import plus sur : une operation renommee (harmonisation, renommage
#          en masse) ou dont seules les majuscules ou les accents different
#          est reconnue en reimportant son releve. Elle etait doublee, ou
#          l'import s'arretait sur << UNIQUE constraint failed >>.
# 1.41.0 : Suite de la relecture de design. Bilan : le verdict et << Ce
#          mois-ci >> dans un seul bandeau, vert ou rouge, detail au survol ;
#          << Solde au ... >> retire (le verdict le donne). Tableaux tries de
#          A a Z au demarrage, pleine largeur, boutons au-dessus. Case
#          Categorie vide a la saisie (elle proposait << Abonnements >>) ;
#          une regle sans categorie est refusee. << Entrees / Sorties >> pour
#          l'argent qui bouge, << Revenus / Depenses >> pour les analyses.
# 1.41.1 : Infobulles lisibles : fond jaune pale et texte noir partout. Elles
#          prenaient les couleurs sombres de Windows, et celle du bandeau
#          Encours carte perdait son fond (texte gris clair sur beige).
# 1.41.2 : Le choix du compte ouvre la rangee d'onglets (il etait au bout).
#          Regles auto et Sous-categories quittent les onglets pour le menu
#          de gauche (Reglages, Mettre au propre...) et s'ouvrent en fenetre.
# 1.41.3 : Icone sans damier : un motif presque invisible, incruste dans le
#          dessin, ressortait sur fond sombre. Dessin inchange.
# 1.41.4 : Audit de design. Types d'operation accentues a l'ecran (la base
#          garde les valeurs sans accents). Bilan : tuile « Reste a pointer »
#          au lieu de « Mouvement pointe », echeances du bandeau une par
#          ligne, courbe du solde plus haute (toutes ses graduations).
#          Pastilles dans les Regles, zero sans couleur au Rapport, milliers
#          separes dans les cases de montant, plus de vide dans Categories,
#          saisie recurrente alignee sur la saisie d'operation, libelle
#          lisible a la largeur minimale de la fenetre.
# 1.41.5 : Cartes et tuiles du Bilan arrondies a 12 px, comme les deux autres
#          applis. << Toute la periode >> au lieu de << Toutes periodes >>
#          (menu, Bilan, Operations, Notice). Gris et rouge un peu plus
#          fonces, lisibles sur le fond creme.
# 1.41.6 : Audit complet avant la sortie. Base abimee annoncee en clair au
#          demarrage, sauvegarde du jour qui ne la copie pas ; aide sur les
#          dates juste ; ligne sans montant ecartee ; pas de faux « aucun
#          decouvert » sans solde de depart ; Texte Unicode, « 12,50- » et
#          « − » lus ; messages d'import qui donnent la cause ; plus de
#          Oui / Non ; « + » sur les mouvements et les restes ; graphique du
#          Bilan lisible, depenses en rouge, mois en cours signale ; fenetres
#          de saisie qui demandent avant de se fermer.
# 1.41.7 : Bilan, << Plus grosses depenses >> : un meme libelle sur une seule
#          ligne, avec son total, et << 2 fois >> a la place de la date.
#          Pareil dans le rapport mensuel.
# 1.41.8 : Menu de gauche range : << Mettre au propre... >> rejoint << Mes
#          donnees >> (plus de section a son nom), << Nettoyer categories >>
#          sans l'emoji du bouton, Notice dans l'ordre du menu.
# 1.41.9 : Menu de gauche a 212 px, comme les deux autres applis (184 avant) ;
#          la fenetre tient toujours en moitie d'ecran.
# 1.41.10 : Numero de version en pied du menu de gauche, comme les deux autres
#           applis.
# 1.41.11 : Nom de l'appli et sous-titre << Vos comptes et votre budget >> en
#           tete du menu de gauche, comme les deux autres applis ; espaces
#           resserres pour tenir sur un portable 1366 x 768.
# 1.41.12 : Infobulles du menu de gauche : << Nouvelle operation >> en a une,
#           << Mise a jour >> dit la meme chose que dans les deux autres applis.
# 1.41.13 : Une phrase par onglet, au survol : ce que chacun contient.
# 1.41.14 : Une categorie tapee garde ses majuscules et minuscules : taper
#           << Alimentation >> ne redonne plus << ALIMENTATION >> deja connue.
# 1.41.15 : Mode sombre : Parametres > Apparence, Clair ou Sombre, au
#           prochain demarrage. Tous les ecrans suivent le theme ; le
#           rapport mensuel reste clair. Week-ends du calendrier lisibles,
#           encadres de la Notice cadres.
# 1.41.16 : Audit du 14/10/2026, lot 1 : aucun export (CSV, JSON, PDF)
#           ne peut plus ecraser le fichier de comptes ; la fusion
#           d'un export verifie le fichier d'abord puis se fait en
#           tout ou rien ; un export JSON qui echoue le dit en clair.
# 1.41.17 : Audit, lot 2 : reimporter un releve dont une ligne est
#           archivee ne bloque plus tout le releve ; une annee sur deux
#           chiffres suit la convention du QIF (99 = 1999, 26 = 2026).
# 1.41.18 : Audit, lot 3 : le Bilan, ses graphiques et le rapport
#           comptent revenus et depenses nets, remboursements deduits
#           comme dans le Budget ; l'alerte de decouvert compte ce qui
#           doit encore passer aujourd'hui.
# 1.41.19 : Audit, lot 4 : le texte d'exemple de la recherche des
#           Operations tient dans son champ, le detail passe dans une
#           infobulle.
# 1.41.20 : Verification de l'audit : la fusion d'un export JSON refuse
#           un montant ou une date illisible avant toute ecriture.
# 1.41.21 : Reprendre un ancien fichier de donnees passe par une copie
#           verifiee avant de remplacer la base vide : une copie
#           interrompue ou abimee la laisse intacte.
# 1.41.22 : Le graphique du Bilan garde le nom entier du mois et son
#           astérisque quand le mois n'est pas terminé.
# 1.41.23 : Au tout premier lancement, Pecule demande Clair ou Sombre.
#           Les releves CSV de LCL sans ligne de titres s'importent.
# 1.41.24 : Notice : la phrase de la recherche globale est accordee
#           (« quelle que soit la periode choisie »).
# 1.41.25 : « Imprimer… » remplace « Rapport mensuel » dans le menu de
#           gauche : rapport du mois, operations affichees (periode et
#           filtres de l'ecran, non pointees comprises) et Bilan avec ses
#           graphiques, toujours en clair, avec apercu et PDF.
# 1.41.26 : Une echeance du Previsionnel peut etre sautee « cette fois-ci »
#           (bouton du Previsionnel, ou question a la suppression de sa
#           ligne prevue) : elle n'est plus attendue ni comptee. Le bandeau
#           du mois nomme aussi les echeances en retard.
# 1.41.27 : L'export CSV de Qonto s'importe : libelle = nom de la
#           contrepartie, date de l'operation ; les operations « En cours »
#           entrent non pointees.
# 1.41.28 : « Appliquer aux operations existantes » (Regles auto) ne range
#           plus que les operations « Non classe » : une categorie deja
#           choisie, par exemple corrigee a la main, n'est jamais remplacee.
# 1.42.0 : Virement de compte a compte : un bouton cree la sortie et l'entree,
#          liees (nouvelle colonne « virement_lie », ajoutee a l'ouverture) ;
#          une correction ou une suppression suit sur l'autre compte, sauf si
#          l'operation y est deja pointee. Taille du texte reglable. Une
#          operation corrigee ne bloque plus l'import. L'archivage previent
#          avant de changer le solde comptable. La sauvegarde du jour est
#          refaite apres une reprise de donnees. Les erreurs imprevues se
#          disent. Seuil de budget unique a 85 %. Titre du bandeau carte :
#          ce qui est prevu, et ce que la banque annonce deja.
# 1.42.1 : Tailles Grande et Tres grande : le contour des cases a cocher et
#          des boutons radio reste entier (le bord gauche disparaissait,
#          surtout en mode sombre).
# 1.42.2 : Import : une saisie prevue reste a la ligne du releve qui porte son
#          montant exact ; une autre ligne de meme libelle ne la prend plus.
# 1.42.3 : Import : un releve qui recouvre une periode saisie a la main est
#          annule avant d'etre enregistre, puis Pecule demande quoi faire
#          (Non par defaut) ; sous le seuil, les doublons possibles sont
#          signales dans le compte rendu.
# 1.42.4 : A la premiere ouverture du mois, Pecule annonce les echeances du
#          Previsionnel pas encore enregistrees ; « Voir et creer... » ouvre
#          l'assistant habituel. Une fois par mois et par compte.
# 1.42.5 : Controle des textes : titres de boites precis, boutons qui disent
#          l'action au lieu de « OK » dans les petites fenetres de saisie,
#          mois a la francaise sur les graphiques, types accentues dans
#          l'export CSV, notice relue.
# 1.42.6 : Recherche : menu « Dans » (Tout / Libelle / Note) dans l'onglet
#          Operations et la Recherche globale, pour ne chercher que dans le
#          libelle ou que dans la note. La Recherche globale s'imprime et
#          s'enregistre en PDF (bouton « Imprimer... »).
# 1.42.7 : Une saisie n'est plus perdue si l'enregistrement echoue (base
#          occupee, disque plein) : la fenetre reste ouverte pour reessayer.
#          Fusionner un ancien export n'ecrase plus les budgets plus recents
#          d'un autre compte (audit independant du 04-11-2026).
# 1.42.8 : Suite de l'audit independant du 04-11-2026. Fusion : un fichier
#          rattache a un compte inconnu est refuse. Import : un montant
#          infini est ecarte (CSV, QIF, OFX). « Memoriser » et « Operation
#          recurrente » marchent aussi depuis Categories et la Recherche
#          globale. Liens des bandeaux du Bilan au clavier. Recherche
#          globale : limite des 500 lignes annoncee, « Modifier... » et
#          Entree. Budget : « Ajouter un budget... » distinct de
#          « Modifier le budget... ». Pointage plus rapide.
# 1.42.9 : Suite de l'audit independant du 04-11-2026. L'export vers une
#          autre installation emporte correspondances de libelles, categories
#          masquees et encours carte, sans rien ecraser. Les tres gros releves
#          s'importent. Le compte rendu d'import cite chaque ligne ecartee avec
#          son motif. Releves a deux colonnes de libelle : le libelle detaille
#          est garde pour les regles et la recherche.
# 1.42.10 : Recherche : un montant tape avec ses centimes (1,03) ne trouve
#           que ce montant exact, et plus 151,03.
# 1.42.11 : La Recherche globale applique aussi le montant exact (elle
#           filtrait a sa facon et la 1.42.10 n'y changeait rien).
# 1.42.12 : Correcteur d'orthographe dans la case Note des fenetres Operation
#           et Virement : mots inconnus soulignes, corrections au clic droit,
#           dictionnaire personnel (mots-perso.txt a cote de la base).
#           Facultatif : sans le module pyspellchecker, rien ne change.
# 1.42.13 : Francais relu (controle du 26-10) : notice sans anglicismes,
#           « 1 deja archivee » accorde, « Toutes les deux semaines ».
# 1.42.14 : Clic droit « Dupliquer... » dans Operations : nouvelle operation
#           pre-remplie depuis celle choisie, sans pointage ni reference.
# 1.42.15 : Import : une saisie a la main (echeance pointee d'avance)
#           passee a la banque un autre jour n'entre plus en double. Les
#           regles lisent aussi les informations du releve.
# 1.42.16 : Textes : annee dite pour le solde d'un nouveau compte, outils
#           de « Mettre au propre » avec l'article, plus de majuscules
#           d'insistance. Filtre Type sans « Cheque » en double. Colonnes
#           Categorie, Sous-categorie et Type plafonnees (Libelle lisible
#           dans la Recherche globale), texte entier au survol.
# 1.42.17 : Theme sombre : cases de saisie et listes deroulantes encadrees
#           d'un contour clair (on ne voyait plus ou cliquer).
# 1.42.18 : Petit bouton « Quitter » en bas du menu de gauche (ligne de la
#           version) et raccourci Ctrl+Q.
# 1.42.19 : Import des releves LCL sans titres : les lignes de solde
#           courtes (quatre colonnes) ne font plus refuser le fichier.
# 1.42.20 : Onglet Operations : colonne Solde (solde apres chaque operation)
#           et recapitulatif sous le tableau (Debit, Credit, Total, Solde
#           en banque, Solde final).
# 1.42.21 : La colonne Solde est aussi dans la liste imprimee et l'export CSV
#           des Operations.
# 1.42.22 : Onglet Operations : le compteur du haut ne dit plus que le nombre
#           de lignes ; le mouvement et les pointees sont dans la bulle d'aide
#           du Total, en bas.
# 1.42.23 : Fenetre « A propos de Pecule » : un clic sur le numero de version,
#           en bas du menu de gauche (auteur, licence MIT, depot).
# 1.42.24 : Dans « A propos de Pecule », le bouton « A propos de l'auteur »
#           (portrait et pseudo public).
# 1.42.25 : Le numero de version n'est plus cliquable : un bouton « A propos »
#           est dans le pied du menu, a cote de « Quitter » ; nouveau portrait.
# 1.42.26 : Budget.ico et auteur.png sont retrouves a cote de l'exe ou dans
#           ses donnees internes ; bouton du pied du menu sans emoji (le
#           libelle s'affichait « A prop ») ; lieu de l'auteur avec le numero
#           du departement.
# 1.42.27 : Fenetre « A propos de Pecule » : le lien du depot n'est plus
#           ecrit ; un bouton « Page du projet sur GitHub » l'ouvre au clic,
#           comme dans Recharges VE.
# 1.42.28 : Notice : la ligne « A propos » du tableau du menu dit que la
#           fenetre de l'auteur montre aussi le departement (correction de texte).
# 1.42.29 : Trois corrections venues de la version Linux : la colonne Solde
#           se lit de ligne en ligne quand plusieurs operations ont la meme
#           date ; la fenetre « Mise a jour » s'agrandit quand le message de
#           confirmation apparait (la fin du texte n'est plus coupee) ; le
#           test de hauteur du menu ne depend plus des polices.
# 1.42.30 : Ventilation d'une operation entre plusieurs categories (clic
#           droit « Ventiler »). Bilan : un clic droit sur une categorie, une
#           source de revenus, une ligne regroupee des plus grosses depenses
#           ou le bandeau Encours carte ouvre le detail de ses operations ;
#           bandeau carte remanie. Un frais « debit differe » n'est plus
#           ecarte a l'import.
# 1.42.31 : Factures jointes aux operations (clic droit « Joindre une
#           facture », 📎 devant le libelle, bouton « Rapprocher des
#           factures » qui propose les liens d'apres le nom des fichiers).
# 1.42.32 : Periode au choix dans l'onglet Operations (bouton « Du ... au
#           ... ») : les operations entre deux dates, a cheval sur plusieurs
#           mois ; l'export CSV et l'impression suivent. Barre d'espace de
#           nouveau acceptee dans Categorie et Sous-categorie. « Enregistrer
#           et nouvelle » garde la date saisie ; changer de compte garde la
#           periode si elle existe dans l'autre compte.
# 1.42.33 : Raccourci « Trimestre precedent » dans la periode au choix.
#           Menu de gauche entier quand sa barre de defilement apparait.
#           Base sans operation : les onglets invitent a importer un releve.
#           Imports : derniere operation QIF gardee, montants « 1,250 »
#           signales.
# 1.42.34 : Import : « ENVOI WERO » retire du libelle affiche, le libelle
#           de la banque reste le libelle d'origine.
# 1.42.35 : Date de fin d'une recurrence : le calendrier s'ouvre sur le
#           mois en cours (il partait de janvier 1900).
# 1.42.36 : Double-clic sur une ligne de part : ouvre la ventilation, le
#           curseur dans la sous-categorie de cette part.
# 1.42.37 : Operation ventilee : la colonne Sous-categorie montre celle de
#           la premiere part.
# 1.42.38 : Premiere part sans sous-categorie : la ligne montre celle de
#           l'operation.
# 1.42.39 : Fenetre du clic droit du Bilan : le libelle dit la date d'achat
#           et le montant du ticket d'une part.
# 1.42.40 : Factures jointes : reserve de 13 mois des copies retirees, export
#           et fusion des factures, trombone dans la Recherche globale, nom du
#           magasin dans le rapprochement.
# 1.42.41 : Export vers une autre installation et « Enregistrer en PDF » :
#           le dossier Documents est propose (et non plus le dossier de
#           lancement du programme).
# 1.42.42 : Rapprochement des factures : un fichier « Anthropic_… » trouve
#           les operations libellees « Anthropique ». Notice relue.
# 1.43.0 : Nouvelle allure : ecrans en cartes blanches, ecrans dans le
#          bandeau de gauche, titre et boutons de saisie en haut de l'ecran,
#          icones au trait (Lucide), fenetres secondaires habillees.
# 1.43.1 : Huit messages disaient encore « onglet » ou « menu de gauche »
#          (dont « Voir l'onglet Budget » au Bilan).
# 1.43.2 : Nouveau portrait dans « À propos de l'auteur ».
# 1.43.3 : Corrections avant la sortie : les outils de catégories ne défont
#          plus un classement choisi ; « Ventiler » ; le Prévisionnel ne
#          recompte plus une échéance saisie ; le tri des Opérations est retenu.
# 1.43.4 : Contrôle à la main : la colonne Libellé n'est plus écrasée, la
#          sous-catégorie proposée est la plus récente (ou celle de la règle),
#          les doublons ne sont plus cochés d'avance, « Pointer » n'est plus
#          proposé sur une opération pointée, menus et listes à la nouvelle allure.
# 1.43.5 : Petits défauts du contrôle à la main (sous-catégorie entière,
#          fenêtres plus grandes, dernier dossier retenu…) ; écran
#          Catégories sans la colonne « Date opér. ».
# 1.43.6 : « Rapprocher des factures » lit aussi une date écrite avec des
#          soulignés dans le nom du fichier (2026_03_01).
# 1.43.7 : Barre de défilement visible en clair comme en sombre ; une
#          catégorie tapée garde de nouveau ses majuscules et minuscules.
# 1.43.8 : Fermeture propre (plus de plantage rare à la sortie) ; nouveau
#          portrait dans « À propos de l'auteur ».
# 1.43.9 : Écran Opérations : le bouton « Nouvelle » en double est retiré
#          (« Nouvelle opération » reste en haut de l'écran, et Insert).
# 1.43.10 : Bilan et rapport du mois : dans « Plus grosses dépenses », un ticket
#   ventilé compte pour un seul achat (il affichait « 3 fois » pour trois parts).
#   Notice : « Soldes des comptes » est sous la liste des comptes.
# 1.43.11 : Démarrage plus court : seul le Bilan est rempli au lancement, les
#          autres écrans le sont quand on les ouvre ; calculs d'échéances
#          allégés. Rien ne change à l'écran.
# 1.43.12 : Cinq défauts de l'audit du 27/12/2026 : solde après un archivage,
#          base interrompue ou occupée prise pour une base abîmée, un seul
#          écran recalculé à chaque changement, libellés reçus par fusion,
#          guillemet jamais fermé dans un CSV.
# 1.43.13 : Impression du Bilan : chaque bloc une seule fois, carte du mois
#          entière ; titre des écrans dans sa couleur ; une sauvegarde externe
#          ratée (clé pleine, retirée) ne laisse plus de dossier trompeur.
# 1.43.14 : Déplier une opération ventilée en bas de la liste montre ses
#          parts : la liste défile juste ce qu'il faut.
# 1.43.15 : Un menu ouvert près du bas de l'écran ne passe plus sous la
#          barre des tâches.
# 1.43.16 : Une liste déroulante ouverte près du bas de l'écran ne passe
#          plus sous la barre des tâches. Dans les PDF, l'icône du titre
#          ne couvre plus le nom, et « pointée » est écrit en toutes lettres.
APP_VERSION = "1.43.16"

# Questionnaire en ligne (Microsoft Forms) où l'on donne son avis ou signale
# un problème. Pécule se contente de l'ouvrir dans le navigateur, et seulement
# à la demande : le logiciel lui-même ne contacte toujours aucun serveur.
FORMULAIRE_AVIS_URL = "https://forms.cloud.microsoft/r/gBQcGGD33d"
TICKETS_GITHUB_URL = "https://github.com/andre12230-png/Pecule/issues"
# Fenêtre « À propos » (18/11/2026). Le titulaire du copyright est le même
# que dans le fichier LICENSE (un test les compare) : le pseudo public de
# l'auteur, jamais son nom civil.
DEPOT_URL = "https://github.com/andre12230-png/Pecule"
COPYRIGHT_TITULAIRE = "2026 andre12230-png"
# Fenêtre « À propos de l'auteur » : pseudo public et département seulement
# (jamais de nom civil ni de commune dans un dépôt public).
AUTEUR_PSEUDO = "andre12230-png"
AUTEUR_LIEU = "07 Ardèche, France"
# Page de la dernière version, et lien direct vers son installeur. Le bouton
# « Mise à jour » les ouvre dans le navigateur, à la demande seulement :
# Pécule ne peut pas savoir seul qu'une version plus récente existe, puisqu'il
# ne se connecte à rien.
PAGE_VERSIONS_URL = "https://github.com/andre12230-png/Pecule/releases/latest"
INSTALLEUR_URL = ("https://github.com/andre12230-png/Pecule/releases/latest/"
                  "download/Pecule-Setup.exe")
# Équivalent pour la version Linux (fichier AppImage). En préparation depuis
# le 29/10/2026 : ce fichier n'est pas encore publié.
APPIMAGE_URL = ("https://github.com/andre12230-png/Pecule/releases/latest/"
                "download/Pecule-x86_64.AppImage")
# Jours d'utilisation avant l'unique invitation à donner son avis.
DELAI_INVITATION_AVIS = 14
# À partir de ce pourcentage, un budget est « presque atteint » : orange dans
# Budget, Bilan et Rapport. Deux valeurs coexistaient, 80 et 85 (audit du
# 30/10/2026) ; 85 était celle du bandeau du Bilan et du Rapport.
SEUIL_BUDGET_PROCHE = 85

CATEGORIES_DEFAUT = [
    "Alimentation", "Transports", "Logement - maison", "Santé",
    "Loisirs", "Shopping", "Abonnements", "Banque et assurances",
    "Impôts et taxes", "Famille", "Cadeaux et dons",
    "Revenus", "Épargne", "Retraits / dépôts", "Virements internes",
    "Transaction exclue", "Non classé",
]

# Les deux catégories qu'on ne peut pas masquer : elles ne servent pas à
# ranger des dépenses mais font marcher le logiciel. « Non classé » accueille
# tout ce qui arrive d'un relevé sans être reconnu ; « Transaction exclue »
# sort une opération du calcul du solde. Les faire disparaître des listes
# priverait l'utilisateur du seul moyen de les choisir à la main.
CATEGORIES_NON_MASQUABLES = ("Non classé", "Transaction exclue")

CATEGORY_COLORS = {
    "Alimentation":          "#E67E22",
    "Transports":            "#3498DB",
    "Logement - maison":     "#8B4513",
    "Santé":                 "#E91E63",
    "Loisirs":               "#9B59B6",
    "Shopping":              "#1ABC9C",
    "Abonnements":           "#2980B9",
    "Banque et assurances":  "#34495E",
    "Impôts et taxes":       "#7F0000",
    "Famille":               "#FF69B4",
    "Cadeaux et dons":       "#E74C3C",
    "Revenus":               "#27AE60",
    "Épargne":               "#16A085",
    "Retraits / dépôts":     "#95A5A6",
    "Virements internes":    "#BDC3C7",
    "Transaction exclue":    "#7F8C8D",
    "Non classé":            "#8A877F",
}

# Normalisation : variantes / catégories des banques → forme canonique.
# Les clés sont comparées SANS accents (cf. utils.canonical_cat, qui applique
# deaccent) : inutile d'ajouter ici des variantes accentuées, elles ne
# seraient jamais consultées.
CANONICAL_CATS = {
    "alimentation": "Alimentation",
    "alimentation et restauration": "Alimentation",
    "transports": "Transports",
    "transport": "Transports",
    "transports et deplacements": "Transports",
    "logement": "Logement - maison",
    "logement - maison": "Logement - maison",
    "maison": "Logement - maison",
    "sante": "Santé",
    "loisirs": "Loisirs",
    "loisirs et culture": "Loisirs",
    "shopping": "Shopping",
    "achats": "Shopping",
    "abonnements": "Abonnements",
    "banque": "Banque et assurances",
    "banque et assurances": "Banque et assurances",
    "assurances": "Banque et assurances",
    "impots": "Impôts et taxes",
    "impots et taxes": "Impôts et taxes",
    "famille": "Famille",
    "cadeaux": "Cadeaux et dons",
    "cadeaux et dons": "Cadeaux et dons",
    "revenus": "Revenus",
    "salaire": "Revenus",
    "epargne": "Épargne",
    "retraits": "Retraits / dépôts",
    "retraits / depots": "Retraits / dépôts",
    "virements internes": "Virements internes",
    "transaction exclue": "Transaction exclue",
    "non classe": "Non classé",
    # Catégories des exports BPCE : sans correspondance, elles créaient des
    # catégories parasites (« A categoriser - sortie d'argent »…) à l'import.
    # Ramenées à « Non classé », elles laissent les règles et les profils de
    # libellés faire la catégorisation.
    "a categoriser - sortie d'argent": "Non classé",
    "a categoriser - rentree d'argent": "Non classé",
    "revenus et rentrees d'argent": "Revenus",
    "loisirs et vacances": "Loisirs",
    "shopping et services": "Shopping",
}

TYPES_OPERATION = [
    "", "Carte bancaire", "Virement", "Virement recu", "Prelevement",
    "Pret", "Cheque", "Retrait d'especes", "Depot d'especes",
    "Frais bancaires", "Autre",
]

# Les types sont enregistrés sans accents (c'est ce qu'écrivent les imports et
# ce que lisent les règles) ; à l'écran, on les écrit en bon français. Seul
# l'affichage change : la base garde « Prelevement » (audit du 04/10/2026).
TYPES_AFFICHES = {
    "Virement recu": "Virement reçu",
    "Prelevement": "Prélèvement",
    "Pret": "Prêt",
    "Cheque": "Chèque",
    "Retrait d'especes": "Retrait d'espèces",
    "Depot d'especes": "Dépôt d'espèces",
}


def type_affiche(valeur) -> str:
    """Le type tel qu'il s'écrit à l'écran ; un type inconnu reste tel quel."""
    valeur = valeur or ""
    return TYPES_AFFICHES.get(valeur, valeur)


# Le chemin inverse : un relevé qui écrit déjà le type accentué (l'export
# Qonto : « Chèque », « Prélèvement ») est enregistré comme les autres
# (« Cheque »). Sans cela, le filtre Type montrait deux lignes « Chèque »
# (contrôle des textes du 04-11-2026, A1).
TYPES_ENREGISTRES = {affiche: interne
                     for interne, affiche in TYPES_AFFICHES.items()}


def type_enregistre(valeur) -> str:
    """Le type tel qu'il s'enregistre dans la base ; un type inconnu reste
    tel quel."""
    valeur = valeur or ""
    return TYPES_ENREGISTRES.get(valeur, valeur)

# Règles d'harmonisation : on lit (libellé + sous-catégorie) sans accents,
# première regex qui matche → catégorie canonique.
HARMONIZE_RULES = [
    # Logement
    # TotalEnergies vend l'électricité ET l'essence. La facture se reconnaît
    # au prélèvement ou à ses mots (électricité, gaz, clients, SA, Direct
    # Énergie) ; tout autre TotalEnergies est une station et va dans
    # Transports — un plein partait en Logement (audit du 23/09/2026). Règle
    # placée AVANT Transports, dont le motif « total » l'attraperait.
    (r"\b(total ?energies? (sa|electricite|gaz|clients)|total direct energie)\b", "Logement - maison"),
    (r"\b(prlv|prelevement|prelvt)\b.*\btotal ?energies?\b", "Logement - maison"),
    (r"\b(loyer|edf|engie|enedis|gdf|veolia|suez|eau|gaz|electric|chauffage|copropriete|syndic|sfr|orange|free|bouygues|telephon|internet|fibre|adsl)\b", "Logement - maison"),
    # « maison » et « jardin » seuls attrapaient la Maison de la presse ou un
    # restaurant « Le Jardin » : on nomme les enseignes (lot du 26/09/2026).
    (r"\b(brico|leroy[\s-]?merlin|castorama|ikea|conforama|but|maisons du monde|ameublement|mobilier|jardiland|truffaut|botanic)\b", "Logement - maison"),
    # Transports
    # « bp » (2 lettres) retiré : il attrapait aussi la Banque Populaire.
    # « total » et « station » seuls attrapaient « REMBOURSEMENT TOTAL » ou une
    # station de ski : on garde les formes des stations-service.
    (r"\b(carburant|station[\s-]?service|essence|total (access|marketing|relais|energies)|totalenergies|shell|esso|avia|intermarche carburant|gazole|sp95|sp98|peage|autoroute|sncf|ratp|tcl|tan|tisseo|stationnement|parking|garage|controle technique|garagiste|entretien vehicule|reparation auto|peugeot|renault|citroen|ford|fiat|vw|volkswagen|assurance auto)\b", "Transports"),
    # Santé
    (r"\b(pharmacie|medecin|docteur|dentist|opticien|hopital|clinique|cpam|mutuelle|harmonie|mgen|laboratoire|kine|kinesi|ostheo|psychologue)\b", "Santé"),
    # Alimentation
    # « boulangerie » et non « boulanger » : Boulanger est l'enseigne
    # d'électroménager (elle reste couverte par la règle Shopping).
    (r"\b(carrefour|leclerc|auchan|intermarche|lidl|aldi|casino|monoprix|super[\s-]?u|hyper[\s-]?u|coop|biocoop|naturalia|grand frais|picard|marche|boulangerie|patisser|boucher|primeur)\b", "Alimentation"),
    (r"\b(mcdo|mc[\s-]?donald|kfc|burger|quick|subway|pizza|restaur|brasserie|bar|cafe|kebab|sushi|brunch)\b", "Alimentation"),
    # Loisirs
    (r"\b(cinema|cine|netflix|spotify|deezer|prime video|disney|amazon prime|canal|playstation|nintendo|xbox|steam|fnac|cultura|micromania|jeu|cinema|gaumont|ugc|pathe|theatre|concert|musee)\b", "Loisirs"),
    # Shopping — « fnac » n'y figure plus : il est déjà pris par Loisirs
    # (culture) juste au-dessus, la première règle qui correspond l'emporte.
    (r"\b(amazon|cdiscount|darty|boulanger|zalando|asos|kiabi|h&m|zara|uniqlo|decathlon|intersport|go sport)\b", "Shopping"),
    # Impôts
    (r"\b(dgfip|tresor public|impot|tva|taxe|cfe|tfh)\b", "Impôts et taxes"),
    # Revenus AVANT la banque : un salaire viré dont le libellé cite la banque
    # (« VIR SEPA SALAIRE ... BNP ») partait en « Banque et assurances ».
    # « remboursement » volontairement ABSENT : la convention est de classer
    # un remboursement dans la catégorie de la dépense d'origine (Samse →
    # Logement, Cofidis → Banque et assurances…), pas en Revenus, où il
    # gonflerait à tort les revenus et le taux d'épargne. « virement recu »
    # aussi : ce peut être le remboursement d'un proche. Sans motif, ces
    # opérations restent « Non classé » et c'est vous qui tranchez. Cette
    # règle ne vaut que pour une RENTRÉE d'argent (cf. suggest_category) :
    # une pension versée n'est pas un revenu.
    (r"\b(salaire|paie|paye|caf|pole emploi|france travail|chomage|retraite|pension)\b", "Revenus"),
    # Banque / assurances
    (r"\b(bpce|cic|credit agricole|banque postale|caisse epargne|societe generale|bnp|hsbc|lcl|cotisation|frais|agios|commission|maaf|matmut|maif|axa|gmf|allianz|maif|assurance habitation|assurance accident)\b", "Banque et assurances"),
    # Épargne
    (r"\b(virement epargne|livret a|ldds|pel|cel|assurance vie|pea|opcvm)\b", "Épargne"),
]
_HARMONIZE_COMPILED = [(re.compile(p, re.IGNORECASE), c) for p, c in HARMONIZE_RULES]


FREQUENCIES = [
    ("weekly", "Hebdomadaire"),
    # « Bimensuel » veut dire deux fois par mois : ce n'est pas le cas ici.
    ("biweekly", "Toutes les deux semaines"),
    ("monthly", "Mensuelle"),
    ("quarterly", "Trimestrielle"),
    ("yearly", "Annuelle"),
]
