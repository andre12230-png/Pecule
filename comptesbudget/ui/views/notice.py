"""Vue Notice (mode d'emploi + glossaire)."""


from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTabWidget,
    QTextBrowser, QTextEdit,
)


class TexteALire(QTextBrowser):
    """Texte long (notice, glossaire) qui ne dépasse pas ~110 signes par
    ligne : au-delà, l'œil perd la ligne suivante (charte, 780 px). La
    largeur suit la fenêtre quand elle est plus étroite : jamais de
    défilement horizontal (relecture du 30/09/2026)."""

    LARGEUR_MAX = 780

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setLineWrapMode(QTextEdit.FixedPixelWidth)
        self.setLineWrapColumnOrWidth(self.LARGEUR_MAX)

    def resizeEvent(self, evenement):
        super().resizeEvent(evenement)
        dispo = max(200, self.viewport().width() - 8)
        self.setLineWrapColumnOrWidth(min(self.LARGEUR_MAX, dispo))

from ...constants import _data_dir
from ...theme import T


def style_notice() -> str:
    """Feuille de style de la Notice, aux couleurs du thème (clair ou
    sombre). Construite à l'affichage : écrite dans NOTICE_HTML, elle
    resterait claire en sombre."""
    return f"""
<style>
  body {{ font-family: 'Segoe UI', sans-serif; font-size: 11pt;
         color: {T['texte_libelle']}; }}
  h1 {{ color: {T['bleu_nuit']}; border-bottom: 2px solid {T['bleu_nuit']};
       padding-bottom: 4px; }}
  h2 {{ color: {T['bleu_nuit']}; margin-top: 22px; }}
  h3 {{ color: {T['bleu_nuit']}; margin-top: 16px; }}
  .tip {{ background: {T['info_fond']}; border-left: 4px solid {T['info_cadre']};
         padding: 8px 12px; margin: 8px 0; }}
  .warn {{ background: {T['erreur_fond']}; border-left: 4px solid {T['erreur_cadre']};
          padding: 8px 12px; margin: 8px 0; }}
  code {{ background: {T['ligne_paire']}; padding: 1px 5px; border-radius: 3px;
         font-family: 'Consolas', monospace; }}
  ul li {{ margin-bottom: 4px; }}
  table {{ border-collapse: collapse; margin: 8px 0; }}
  th, td {{ border: 1px solid {T['filet']}; padding: 4px 8px; }}
  th {{ background: {T['entete_haut']}; }}
  kbd {{ background: {T['ligne_paire']}; border: 1px solid {T['filet']};
        border-radius: 3px; padding: 1px 6px;
        font-family: 'Consolas', monospace; font-size: 10pt; }}
</style>
"""


def encadres_visibles(html: str) -> str:
    """Les encadrés « astuce » (class="tip") et « attention » (class="warn")
    en tableaux d'une case, avec un vrai cadre de leur couleur.

    Qt ne dessine pas le trait de gauche (border-left) d'un bloc : seul un
    fond à peine différent de la page les distinguait, surtout en sombre
    (relecture du 14/10/2026). Un tableau, lui, porte son cadre."""
    import re
    couleurs = {"tip": ("info_fond", "info_cadre"),
                "warn": ("erreur_fond", "erreur_cadre")}

    def tableau(m):
        fond, cadre = couleurs[m.group(2)]
        return (f'<table width="100%" border="1" cellspacing="0" '
                f'cellpadding="8" style="border-style:solid; '
                f'border-color:{T[cadre]}; margin-top:8px; '
                f'margin-bottom:8px;"><tr><td style="background-color:'
                f'{T[fond]}; border-color:{T[cadre]};">{m.group(3)}'
                f'</td></tr></table>')
    return re.sub(r'<(div|p) class="(tip|warn)">(.*?)</\1>', tableau, html,
                  flags=re.S)


def style_glossaire() -> str:
    """Feuille de style du Glossaire, aux couleurs du thème."""
    return f"""
<style>
  body {{ font-family: 'Segoe UI', sans-serif; font-size: 11pt;
         color: {T['texte_libelle']}; }}
  h1 {{ color: {T['bleu_nuit']}; border-bottom: 2px solid {T['bleu_nuit']};
       padding-bottom: 4px; }}
  dt {{ font-weight: bold; color: {T['bleu_nuit']}; margin-top: 12px;
       font-size: 12pt; }}
  dd {{ margin-left: 16px; margin-bottom: 6px; color: {T['texte_libelle']}; }}
  code {{ background: {T['ligne_paire']}; padding: 1px 5px; border-radius: 3px;
         font-family: 'Consolas', monospace; }}
</style>
"""


NOTICE_HTML = """

<h1>📖 Notice d'utilisation</h1>

<p>Bienvenue dans <b>Pécule</b>, votre outil de gestion bancaire personnelle.
Cette notice vous guide à travers les principales fonctionnalités.</p>

<h2>1. Premier démarrage</h2>
<ol>
  <li><b>Commencer par importer un relevé</b> — le plus simple. Au tout premier lancement, la
      fenêtre d'accueil propose le bouton « Importer mon premier relevé… ». Pécule lit le
      relevé, puis vous pose une seule question : le solde de votre compte au jour de la
      <b>dernière opération</b> du relevé — le site de votre banque l'affiche à côté de chaque
      opération, et votre relevé mensuel le donne aussi. Il règle alors seul la date et le solde
      de départ : le Bilan affiche aussitôt votre solde, historique compris. Si vous
      refermez cette question, le bandeau orange du Bilan la repose d'un clic
      (« Indiquer le solde »), et elle revient à l'ouverture suivante.
      <br>Pourquoi ce jour-là, et pas aujourd'hui ? Si le relevé s'arrête quelques jours plus
      tôt, les opérations d'entre-deux seraient comptées deux fois au prochain import.</li>
  <li><b>Ou configurer le solde de départ vous-même</b>, via <code>Paramètres</code> dans le
      bandeau de gauche — à tout moment, et d'office si vous choisissez « Démarrer à neuf » à
      l'accueil. Indiquez la date à laquelle vous commencez votre suivi et le solde que vous
      aviez en banque à cette date. Sur un compte encore vide, c'est la <b>date du jour</b>
      qui vous est proposée : tapez simplement le solde que votre banque affiche aujourd'hui.
      Cette valeur sert de base pour calculer votre solde réel à toute date ultérieure.
      <br><b>Tant qu'il n'est pas renseigné</b>, un bandeau orange le rappelle en tête du Bilan :
      le grand chiffre du solde n'y additionne alors que vos opérations.
      <br><b>Les opérations antérieures à cette date</b> restent visibles dans les listes et les
      graphiques, mais <b>n'entrent pas</b> dans le solde : leur total est censé être déjà compris
      dans le solde de départ. C'est la date de <b>débit</b> qui compte : un achat par carte
      de décembre débité en janvier entre bien dans un solde qui part du 1<sup>er</sup> janvier.
      Si vous importez un historique plus ancien que votre date de départ, Pécule
      propose de <b>reculer la date</b> à la plus ancienne opération, avec un solde de
      départ qu'il calcule pour que <b>le solde d'aujourd'hui ne change pas</b> — c'est
      le cas classique où l'on a saisi le solde du jour avant d'importer son relevé.
      Tant que ce n'est pas fait, un second bandeau le rappelle, avec le même lien.
      <br><b>Chaque compte a le sien</b> : si vous en suivez plusieurs, le réglage
      s'applique au compte affiché, dont le nom est rappelé dans le titre de la
      fenêtre des paramètres.</li>
  <li><b>Importer vos relevés bancaires</b> en CSV (voir l'OFX juste après) : trois moyens possibles
      <ul>
        <li>Bouton <code>Importer un relevé</code>, en haut à droite de chaque écran ; la
            fenêtre s'ouvre dans le dossier de votre dernier relevé (la première fois,
            dans Téléchargements)</li>
        <li><b>Glisser-déposer</b> un ou plusieurs fichiers directement sur la fenêtre</li>
        <li>Saisie manuelle via <code>Nouvelle opération</code>, juste à côté</li>
      </ul>
      Pécule lit les CSV des banques françaises — les colonnes sont reconnues par leur nom :
      séparateur point-virgule, dates JJ/MM/AAAA (« 5/9/2026 » et « 05/09/26 » sont aussi lues),
      encodage Windows-1252 <b>ou UTF-8</b> (détecté
      automatiquement). Les doublons sont ignorés — même entre deux relevés qui se chevauchent,
      même face à une opération saisie à la main, et même si vous avez renommé ou harmonisé ses
      libellés entre-temps — et les lignes à la date ou au montant illisible sont
      écartées et signalées, jamais enregistrées à 0&nbsp;€ : le compte rendu les cite
      telles qu'écrites dans le fichier, avec la raison du refus (les cinq premières dans le
      message, toutes derrière le bouton <b>« Afficher les détails… »</b>, d'où l'on peut les
      copier). Un montant écrit avec trois chiffres après la virgule ou le point
      (« 1,250 ») est lu comme des milliers (1&nbsp;250&nbsp;€) : la ligne est importée,
      mais le compte rendu la cite pour que vous la vérifiiez. Un très long relevé, même de plusieurs dizaines de milliers de lignes, s'importe
      d'un bloc. Une saisie à la main que la banque passe un autre jour (une échéance
      prévue le 4 et prélevée le 5, par exemple) est reconnue si le montant est exactement
      le même, à quatre jours près, hors carte, et sans hésitation possible : la ligne du
      relevé complète alors votre saisie (date, référence), qui garde son libellé et sa
      catégorie. Seule limite : quand plusieurs opérations du même montant sont possibles,
      ou pour un achat par carte, rien n'est rapproché. Le
      compte rendu signale alors les <b>doublons possibles</b> (même montant, à quatre jours
      près) ; s'ils sont nombreux, le relevé recouvre sans doute une période déjà saisie :
      l'import est annulé et Pécule vous demande quoi faire, <b>Ne pas importer</b> étant le
      choix par défaut. Le mieux est alors de télécharger une période plus courte.
      Si le relevé contient une colonne
      <b>Pointage</b> (« x » = passée en banque), les opérations concernées sont <b>pointées
      automatiquement</b> ; s'il n'en contient pas — le cas de la plupart des banques —
      <b>toutes</b> les opérations importées sont pointées, un relevé ne portant que des
      opérations déjà passées en banque (§&nbsp;5). Elles sont aussi <b>classées d'après leur
      libellé</b> : « CARREFOUR » part en Alimentation, « EDF » en Logement… Ce que vous avez
      décidé passe d'abord — catégorie fournie par la banque, vos règles, vos habitudes — et
      ce classement automatique ne comble que ce qui resterait « Non classé ».
      Un nom de catégorie du relevé que vous employez déjà est gardé tel quel.
      Un envoi <b>Wero</b> (« ENVOI WERO JEAN EXEMPLE ») s'affiche sous le seul nom du
      destinataire (« JEAN EXEMPLE ») ; le libellé complet de la banque reste le libellé
      d'origine, que lisent vos règles et la recherche.
      La ligne récapitulative du <b>débit différé</b> de la carte
      (« DEBIT DIFFERE… », « CUMUL DES DEBITS DIFFERES », « DEPENSES CARTE… » au
      <b>Crédit&nbsp;Agricole</b>) n'est <b>jamais importée</b> : elle
      totalise des achats qui se comptent un par un — dans le même relevé, ou dans le
      <b>relevé de la carte</b>, que certaines banques donnent à part : importez-le
      alors aussi. Ce sont bien ces achats-là que Pécule garde, à leur date d'achat — votre solde peut donc différer
      quelques jours de celui de la banque, qui ne les débite qu'en bloc le mois suivant.
      La <b>cotisation</b> de la carte, elle, reste une dépense comme une autre, et un
      <b>frais</b> de la banque qui cite le débit différé (« FRAIS … DEBIT DIFFERE »,
      une commission, un retard) est importé normalement.
      L'export CSV de <b>Qonto</b> est reconnu tel quel : le libellé est le nom de la
      contrepartie, la date celle de l'opération ; les opérations « En cours » entrent
      <b>non pointées</b> et se pointent d'elles-mêmes au relevé suivant, une fois passées.
      Son export Excel (.xlsx) doit d'abord être enregistré en CSV.
      Si un CSV ne donne <b>aucune opération</b>, votre banque n'est peut-être pas
      encore connue : la boîte « Import incomplet » vous invite alors à envoyer, par
      <b>💬 Votre avis</b>, le nom de la banque et la seule ligne des titres des
      colonnes — jamais un montant, un libellé ni un numéro de compte.
  </li>
  <li><b>Télécharger le relevé au format OFX</b> quand votre banque ne propose plus le
      CSV — ou que vous le préférez. Même bouton, même glisser-déposer : Pécule reconnaît le
      fichier à son extension <code>.ofx</code> (ou <code>.qfx</code>) et le traite comme un
      relevé, avec la même détection des doublons, les mêmes règles de catégorisation et le
      même pointage automatique.
      <ul>
        <li>Les deux versions du format sont acceptées : la <b>1.x</b> (la plus répandue chez
            les banques françaises) comme la <b>2.x</b>, écrite en XML.</li>
        <li>Le <b>type d'opération</b> (prélèvement, virement, prêt, frais bancaires…) est
            déduit du libellé, l'OFX ne le transportant pas aussi précisément que le CSV.
            Une somme <b>reçue</b> n'est jamais rangée en paiement par carte : un
            « CB&nbsp;AMAZON » créditeur est un remboursement.</li>
        <li>Le relevé de la <b>carte à débit différé</b> est reconnu comme tel : ses achats
            prennent pour date de valeur le <b>4 du mois qui suit la fin du relevé</b>, jour
            habituel du prélèvement groupé. Ils ne pèsent donc sur le solde qu'à cette date,
            comme à la banque. Si votre banque prélève un autre jour, le solde s'en écarte de
            quelques jours : la date de valeur se corrige dans la fiche de l'opération.</li>
        <li>Chaque opération porte l'<b>identifiant unique</b> que lui donne la banque : un
            relevé réimporté par erreur ne crée aucun doublon, même si vous avez renommé les
            libellés entre-temps.</li>
      </ul>
  </li>
  <li><b>Reprendre l'historique d'un autre logiciel</b>, au format <b>QIF</b> : c'est le
      format d'échange qu'exportent Microsoft&nbsp;Money, Quicken, GnuCash, HomeBank et la
      plupart des gestionnaires de comptes. Même bouton, même glisser-déposer : Pécule
      reconnaît le fichier à son extension <code>.qif</code> et le traite comme un relevé,
      avec la même détection des doublons et les mêmes règles de catégorisation.
      <ul>
        <li>Les dates sont interprétées automatiquement, que le fichier soit européen
            (jour/mois) ou américain (mois/jour), de même que les montants
            (« 1&nbsp;234,56 » ou « 1,234.56 »).</li>
        <li>La catégorie du fichier (« Alimentation:Supermarché ») devient catégorie et
            sous-catégorie ; un <b>virement vers un autre compte</b> est signalé en note
            plutôt que rangé dans une catégorie de dépense qui fausserait votre budget.</li>
        <li>Une opération <b>ventilée</b> sur plusieurs catégories est reprise pour son
            montant total, avec sa première catégorie : l'import ne reprend pas le
            découpage. Vous pouvez ensuite la ventiler dans Pécule (voir « Ventiler une
            opération entre plusieurs catégories »).</li>
        <li>Un montant écrit avec trois chiffres après la virgule ou le point
            (« 1,250 ») est lu comme des milliers (1&nbsp;250&nbsp;€) et le compte rendu le
            cite pour que vous le vérifiiez, comme pour un relevé CSV.</li>
        <li><b>Un fichier contenant plusieurs comptes est refusé</b>, sans rien enregistrer.
            Un import va dans le compte ouvert : exportez un compte à la fois depuis votre
            ancien logiciel, puis importez chacun dans son compte.</li>
      </ul>
  </li>
</ol>

<p><b>Clair ou sombre ?</b> La question vous est posée au tout premier lancement.
Sans réponse, Pécule s'affiche en clair, que Windows
soit réglé en mode clair ou sombre. Pour changer d'avis ensuite : <code>⚙️ Paramètres</code>,
partie « Apparence », choisissez <b>Sombre</b> puis <b>Enregistrer</b>. Le changement
s'applique au <b>prochain démarrage</b> de Pécule, pour tous vos comptes. Le rapport
mensuel, lui, reste toujours clair, comme le papier où il s'imprime.</p>

<p><b>Le texte est trop petit ?</b> Dans <code>⚙️ Paramètres</code>, partie « Apparence », choisissez
la <b>Taille du texte</b> : Normale, Grande ou Très grande. Toute la fenêtre grandit avec le texte,
au <b>prochain démarrage</b> de Pécule. Une taille trop grande pour votre écran est grisée. Plus la
taille est grande, plus la fenêtre a besoin de largeur : si vous partagez l'écran entre deux fenêtres
et que Pécule déborde sur sa voisine, revenez à Normale.</p>

<h2>2. Plusieurs comptes</h2>
<p>Pécule peut suivre <b>plusieurs comptes bancaires</b> : un compte courant et
un livret, deux comptes d'un même foyer, un compte dédié à une maison…
Tant que vous n'en avez qu'un, rien ne change à l'écran.</p>
<ul>
  <li><b>Créer un compte</b> : bouton <code>Mes comptes</code> du bandeau de
      gauche, puis <code>➕ Ajouter</code>. Donnez-lui un nom et le solde qu'il
      avait à votre date de départ.</li>
  <li><b>Changer de compte</b> : la liste <b>Compte</b>, en haut du bandeau
      de gauche (au-dessus des écrans), apparaît dès qu'il y a deux
      comptes, avec le lien <b>Soldes des comptes</b> juste dessous. Le compte choisi commande
      <b>tout l'écran</b> : bilan, opérations, budget, prévisionnel, rapport
      mensuel et recherche. Le nom du compte est rappelé dans le titre de la
      fenêtre, pour ne jamais s'y tromper. La période choisie en haut est
      gardée si l'autre compte a des opérations à cette date (pratique pour
      comparer un même mois sur deux comptes) ; sinon, Pécule revient au mois
      en cours.</li>
  <li><b>Les soldes de tous les comptes</b> : bouton
      <code>📊 Soldes des comptes</code>, juste sous la liste. Il donne, pour
      chaque compte, le solde <b>en banque</b> (opérations pointées, comme le
      Bilan), ce qui n'est <b>pas encore pointé</b>, et le <b>solde
      comptable</b> qui réunit les deux — puis le <b>total</b> de tous les
      comptes. Un double-clic sur un compte l'affiche. Le reste de l'écran
      (Bilan, Opérations, Budget…) montre toujours un seul compte à la
      fois : celui choisi dans la liste.</li>
  <li><b>Ce qui est propre à chaque compte</b> : les opérations, les budgets,
      le prévisionnel et le solde de départ.</li>
  <li><b>Ce qui est commun à tous les comptes</b> : les règles automatiques,
      les catégories, les sous-catégories et les libellés harmonisés. Une règle
      écrite une fois sert donc partout.</li>
  <li><b>Au lancement, Pécule ouvre toujours le premier compte de la liste</b>,
      et non le dernier consulté : retrouver l'application sur un compte
      secondaire ferait saisir ou importer au mauvais endroit. Mettez donc en
      tête celui que vous utilisez le plus : dans <code>🏦 Mes comptes</code>,
      les boutons <b>⬆ Monter</b> et <b>⬇ Descendre</b> rangent la liste, et le
      compte du haut est marqué « ouvert au lancement ».</li>
  <li><b>Importer un relevé</b> alimente le compte affiché : vérifiez-le avant
      d'importer.</li>
  <li><b>🔁 Virement</b>, dans l'écran Opérations, enregistre un virement entre
      deux de vos comptes : la sortie et l'entrée sont créées d'un coup, classées
      « Virements internes ». Elles restent ⏳ prévues jusqu'à l'import du relevé
      de chaque compte, qui les complète sans doublon. Corriger la date ou le
      montant d'un côté corrige l'autre, et supprimer l'un supprime l'autre, sauf
      si cet autre côté est déjà pointé : il correspond alors au relevé, et Pécule
      n'y touche pas. Le bouton n'apparaît qu'à partir de deux comptes. Pécule ne
      passe aucun ordre à votre banque : le virement réel reste à faire chez elle.</li>
  <li><b>Supprimer un compte</b> efface aussi ses opérations, ses budgets et ses
      récurrences. L'application demande confirmation, et refuse de supprimer le
      dernier compte.</li>
</ul>
<p>Si vous utilisiez Pécule avant cette possibilité, vos données ont été
rattachées à un compte nommé <b>Compte courant</b> : rien n'a bougé.</p>

<h2>3. Les écrans</h2>
<p>Les cinq écrans se choisissent dans le <b>bandeau de gauche</b> : Bilan,
Opérations, Budget, Catégories et Prévisionnel. L'écran ouvert y est surligné
en bleu ; son nom et une phrase qui dit ce qu'il contient s'affichent en haut,
avec à droite les deux boutons de saisie, <b>Importer un relevé</b> et
<b>Nouvelle opération</b>. Au clavier, <kbd>Ctrl+Tab</kbd> passe à l'écran
suivant et <kbd>Ctrl+Maj+Tab</kbd> au précédent.</p>

<h3>Bilan (tableau de bord)</h3>
<p>Vue d'ensemble avec 4 indicateurs clés, le verdict du mois, l'évolution sur
12 mois, la répartition des dépenses par catégorie (une barre par catégorie,
avec son montant et sa part), la courbe du solde en fin de mois, et les listes
« Sources de revenus » et « Plus grosses dépenses ».
Dans cette dernière, plusieurs dépenses au même libellé tiennent sur une seule
ligne, avec leur total : elle indique alors « 2 fois » (ou plus) à la place de
la date. Une opération ventilée ne compte que pour un achat, quel que soit son
nombre de parts. Si ces dépenses sont dans des catégories différentes, la pastille de la
ligne est grise, et le rapport du mois les nomme toutes (« Shopping, Loisirs »).</p>
<p><b>Voir le détail d'une ligne : clic droit.</b> Un clic droit sur une barre de
« Répartition des dépenses » ou une ligne de « Sources de revenus » ouvre aussitôt une petite
fenêtre avec les opérations de cette catégorie sur la période affichée (date,
libellé, montant) et leur total, égal au montant de la ligne. Même geste sur une
ligne « 2 fois » (ou plus) de « Plus grosses dépenses » : la fenêtre liste les
dépenses regroupées. Une opération ventilée y figure par sa part, comme dans le
Bilan. Pour retrouver une ligne dans l'écran Opérations, son libellé précise
entre parenthèses le montant du ticket entier quand la ligne n'en est qu'une part
(« part de -150,00 € »), et la date d'achat quand la colonne Date montre un autre
jour : avec le sélecteur « Date » sur valeur, c'est le jour où la banque prélève
un achat fait à la carte à débit différé (« achat du 17/11/2026 »). Ces fenêtres
se lisent seulement : pour corriger une opération, passez par
l'écran Opérations.</p>
<p>La tuile <b>« 💼 Solde bancaire réel (pointé) »</b> donne le solde réel du compte :
solde initial + les seules opérations <i>pointées</i> (vérifiées sur le relevé). Il est
<b>toujours calculé en date de valeur</b>, quel que soit le sélecteur « Date » en haut de
la fenêtre : les achats par carte à débit différé n'y entrent donc que le jour où la banque les
prélève (au prélèvement groupé du mois suivant), pas avant. La tuile
<b>« ✔ Reste à pointer »</b>, elle, additionne les opérations <i>pas encore
pointées</i> de la période affichée : ce qui n'est pas encore passé en banque.
<b>À 0,00 €, avec « Tout est pointé », la période est entièrement
rapprochée</b>. Sinon, son sous-titre donne le nombre d'opérations à pointer et
le total déjà pointé, à comparer à votre relevé. Cette tuile s'appelait « Mouvement
pointé » jusqu'à la 1.41.3 et affichait ce total pointé — souvent le même
chiffre que la tuile voisine.</p>
<p>La tuile <b>« Mouvement du mois »</b> porte sous son chiffre les deux moitiés
qui le composent — « 2 000,00 € entrés (5) − 2 300,00 € sortis (46) ». Elles
occupaient deux tuiles séparées (« Revenus » et « Dépenses ») jusqu'à la
1.30.0 : trois cases pour deux informations. Son <b>titre suit la période</b> :
« Mouvement de l'année » sur une année, « Mouvement — toute la période » sur
tout l'historique.</p>
<p>Des quatre tuiles, <b>trois suivent la période</b> choisie en haut : le
mouvement, le taux d'épargne, et le pointé. Seul le
<b>solde bancaire réel</b> n'en dépend pas : c'est le solde de votre compte
<b>aujourd'hui</b>, celui que vous comparez à votre relevé — il porte d'ailleurs
sa date sous le chiffre. Pour le solde d'un mois passé, lisez le verdict, en
tête du bandeau du mois : il donne celui du dernier jour de ce mois-là.</p>
<p><b>Mettre de côté n'est pas dépenser.</b> Un virement vers votre livret,
classé dans la catégorie <code>Épargne</code>, n'est compté ni comme une
dépense ni comme un revenu dans le <b>taux d'épargne</b>, les graphiques et
la répartition des dépenses : il ferait sinon baisser votre taux d'épargne au
moment même où vous épargnez. La tuile « Mouvement », qui dit ce qui a bougé
sur le compte, le compte bien, elle.</p>

<h3>Opérations</h3>
<p>Liste complète des transactions avec filtres (catégorie, type, sens, pointage) et un champ
de recherche qui accepte le libellé, la note, mais aussi un <b>montant</b> (45,30) ou une
<b>date</b> (12/05/2026). Un montant tapé avec ses centimes trouve ce montant exact :
« 1,03 » ne ramène pas une dépense de 151,03&nbsp;€ ; tapé sans centimes (« 151 »), il
trouve tous les montants qui le contiennent. Le menu <b>Dans</b>, à côté, limite la recherche au
<b>libellé</b> seul ou à la <b>note</b> seule : chercher « total » dans le libellé
trouve la station-service sans ramener l'opération dont la note dit « total de
la carte ». Il revient sur <b>Tout</b> pour chercher partout. La colonne <b>P</b> permet de pointer chaque opération d'un simple clic
(<code>○</code> non pointée / <code>✔</code> pointée et vérifiée sur le relevé).
Les colonnes <b>Date opér.</b> et <b>Date valeur</b> sont affichées séparément, avec
indication ⏱ orange si elles diffèrent (débit différé).</p>
<p>La colonne <b>Solde</b> donne le solde du compte après chaque opération, quels
que soient les filtres. Sous le tableau, <b>Débit</b>, <b>Crédit</b> et <b>Total</b>
portent sur les lignes affichées ; <b>Solde en banque</b> est celui du Bilan (départ
plus opérations pointées), et <b>Solde final</b> compte en plus les opérations non
pointées ou datées d'avance : le solde quand tout sera passé en banque. La colonne
<b>Solde</b> figure aussi dans la liste imprimée et dans l'export CSV. Le compteur d'en haut ne
donne que le nombre d'opérations : survolez <b>Total</b> pour lire le mouvement des
lignes affichées et la part des lignes pointées.</p>
<p><b>Période au choix</b> : le bouton <b>📅 Du … au …</b>, dans la rangée des
filtres, affiche les opérations entre deux dates de votre choix, à cheval sur
plusieurs mois — pratique pour retrouver un virement ou un chèque passé en banque deux
ou trois mois plus tard. Choisissez les deux dates (elles sont comprises dans la
période), ou un raccourci : <b>30 derniers jours</b>, <b>3 derniers mois</b>, <b>Trimestre
précédent</b> (le trimestre entier avant celui en cours : en décembre, de
juillet à septembre), <b>Depuis le début de
l'année</b>, <b>Depuis le 1er du mois affiché</b>. Une ligne jaune
« Période au choix : du … au … » rappelle alors au-dessus de la liste que la
barre du haut ne commande plus cet écran ; le Bilan, le Budget et les
Catégories, eux, la suivent toujours. Les autres filtres s'ajoutent à la
période, la date utilisée suit le sélecteur <b>Date</b> (opération ou valeur),
et l'export CSV comme l'impression « Opérations affichées » reprennent la même
période. Le filtre <b>Non pointées</b> montre toujours toutes les non pointées.
Cliquez sur <b>✕ Revenir à la barre du haut</b> pour en sortir ; Pécule ne
retient pas cette période d'un lancement à l'autre.</p>
<p><b>Numéro de chèque</b> : choisissez le type <b>Chèque</b> dans le formulaire,
un champ <b>N° de chèque</b> apparaît. Le numéro s'affiche ensuite dans la
colonne <b>Type</b> (« Chèque n° 1234567 ») et se retrouve par la recherche.
Pour un chèque importé, Pécule reprend le numéro que la banque a écrit dans son
libellé — parfois tronqué (« …0132 »), vous pouvez alors le compléter.</p>
<p><b>Sens de l'opération</b> : si vous enregistrez en <b>dépense</b> quelque
chose qui ressemble à une entrée d'argent — type <b>Virement reçu</b> ou
<b>Dépôt d'espèces</b>, ou catégorie <b>Revenus</b> — Pécule vous le signale et
vous demande de confirmer. Une recette saisie du mauvais côté fausse le solde de
<b>deux fois</b> son montant : c'est l'erreur la plus difficile à retrouver
ensuite. Vous restez libre de répondre oui.</p>
<ul>
  <li><b>Double-clic</b> sur une ligne → ouvre le formulaire de modification (sur une part d'opération ventilée : la fenêtre de ventilation)</li>
  <li><b>Touche <kbd>Entrée</kbd></b> → modifie l'opération sélectionnée</li>
  <li><b>Touche <kbd>Suppr</kbd></b> → supprime l'opération sélectionnée</li>
  <li><b>Touche <kbd>Inser</kbd></b> → nouvelle opération</li>
  <li><b>Barre d'espace</b> → pointe ou dépointe les lignes sélectionnées</li>
  <li><b>Touche <kbd>Échap</kbd></b> → ferme le formulaire sans enregistrer</li>
  <li><b>Ctrl+Entrée</b>, dans le formulaire d'une nouvelle opération →
      enregistre et rouvre aussitôt une fenêtre vide</li>
</ul>
<p>Pour saisir plusieurs opérations à la suite (un relevé recopié à la main,
par exemple), le formulaire d'une <b>nouvelle</b> opération propose un bouton
<b>« Enregistrer et nouvelle »</b> : il enregistre, puis rouvre une fenêtre
vide, déjà placée à la date de l'opération que vous venez d'enregistrer
(un nouveau clic sur « Nouvelle opération » repart de la date du jour). La liste se met
à jour au fur et à mesure.</p>

<h3>✂ Ventiler une opération entre plusieurs catégories</h3>
<p>Un ticket de supermarché mêle souvent des courses, des produits d'entretien
et un cadeau. Pour le répartir, faites un <b>clic droit</b> sur l'opération,
puis <b>« ✂ Ventiler entre plusieurs catégories… »</b>. Choisissez la
catégorie et le montant de chaque part, à partir de la deuxième : la première
prend automatiquement <b>le reste du montant</b>. Il faut au moins deux parts,
et leur somme doit faire le montant de l'opération au centime près
(« Enregistrer » reste grisé sinon). Une part ne peut pas être une
« Transaction exclue » : c'est l'opération entière qu'on exclut.</p>
<p><b>Ce qui change, et ce qui ne change pas.</b> L'opération garde son montant,
sa date et son pointage : le <b>Solde</b>, le pointage et le rapprochement avec
le relevé ne bougent pas. Le <b>Budget</b>, l'écran Catégories, le Bilan et le
rapport mensuel comptent, eux, chaque part dans sa catégorie : un ticket de
100&nbsp;€ ventilé en 70&nbsp;€ d'Alimentation et 30&nbsp;€ d'entretien ne
compte que 70&nbsp;€ dans le budget Alimentation.</p>
<p><b>Dans la liste.</b> Une opération ventilée porte, dans la colonne
Catégorie, une étiquette sur fond bleuté : <b>« ▸ ✂ 2 catégories »</b>. Un
<b>clic</b> sur cette étiquette montre les parts juste en dessous (écrites en
bleu) ; un second clic les cache. Le survol donne le détail des parts. La
sous-catégorie affichée (dans l'écran Opérations, en gris à la suite de la
catégorie ; ailleurs, dans sa colonne) est celle de la <b>première part</b>
(si elle n'en a pas, celle de l'opération). Le
filtre <b>Catégorie</b> et la <b>Recherche globale</b> retrouvent l'opération
par la catégorie de n'importe laquelle de ses parts.</p>
<p><b>Modifier ou annuler.</b> Pour changer les parts, refaites
clic droit › Ventiler…, ou faites un <b>double-clic sur une part</b> affichée
en bleu : la même fenêtre s'ouvre, prête à recevoir la sous-catégorie de
cette part. Le bouton <b>« Ne plus ventiler »</b> rend à
l'opération sa catégorie unique. Si vous corrigez le <b>montant</b> d'une
opération ventilée, ses parts suivent : la première prend la différence (ou,
si elle tombait à zéro, toutes les parts sont ajustées en proportion), et un
message <b>« Ventilation ajustée »</b> le dit. Un montant mis à zéro ou passé
de l'autre côté (une dépense devenue une entrée) retire la ventilation. Une
opération ventilée supprimée par erreur revient avec ses parts par
<b>« ↩ Annuler la suppression »</b>.</p>
<p><b>Traitements en masse.</b> Renommer une catégorie ou une sous-catégorie
renomme aussi les parts. En revanche, les règles auto, l'harmonisation et
« Changer la catégorie » sur une sélection laissent de côté les opérations
ventilées (un message le signale) : leurs parts ont été réparties à la main.</p>
<p><b>Exports.</b> L'export CSV garde une ligne par opération, au montant
total ; une opération ventilée y porte « Ventilée (2 catégories) » et une
dernière colonne <b>Ventilation</b> en donne le détail.
<b>« Exporter vers une autre installation »</b> emporte les parts avec leur
opération.</p>
<p><b>Limite.</b> Une opération récurrente du Prévisionnel ne se ventile pas :
une échéance créée par <b>« Générer les échéances du mois »</b> arrive avec la
seule catégorie de la récurrence, à ventiler ensuite si besoin.</p>

<h3>📎 Joindre une facture à une opération</h3>
<p>Pour garder la facture ou le ticket d'un achat avec son opération, faites un
<b>clic droit</b> sur l'opération, puis <b>« 📎 Joindre une facture… »</b>, et
choisissez le fichier : un <b>PDF</b> ou une <b>image</b> (png, jpg). Pécule en
garde une <b>copie</b> dans ses données (dossier <code>pieces\\</code>, à côté
de <code>comptes.db</code>) : votre fichier d'origine n'est ni déplacé ni
modifié. Une opération peut avoir plusieurs factures ; la même facture jointe
deux fois à la même opération n'est gardée qu'une fois.</p>
<p><b>Dans la liste.</b> Une opération qui a une facture porte un
<b>📎</b> devant son libellé, dans l'écran Opérations comme dans la
<b>Recherche globale</b>. Son clic droit, dans l'écran Opérations, propose
alors <b>« 📄 Ouvrir « nom de la facture » »</b> (la facture s'ouvre avec le
programme habituel de votre ordinateur) et <b>« ✖ Retirer « nom de la facture »… »</b> :
retirer ne touche jamais votre
fichier d'origine ; la copie de Pécule est effacée au bout d'environ 13 mois
(voir « Sauvegarde des données »).</p>
<p><b>Rapprocher tout un dossier.</b> Le bouton
<b>« 📎 Rapprocher des factures »</b>, en haut de l'écran Opérations, relie
d'un coup les factures d'un dossier aux opérations du compte affiché. Pécule
lit la <b>date</b> et le <b>montant</b> dans le <b>nom</b> de chaque fichier,
par exemple <code>Boutique_2026-03-01_120,00EUR.pdf</code> (la date peut aussi
s'écrire <code>2026_03_01</code> ; il n'ouvre pas les
fichiers), puis cherche une opération de même montant, de quelques jours avant
la date de la facture jusqu'à un mois après. Le début du nom, avant la date,
désigne le <b>magasin</b> : seules les opérations dont le libellé (celui
affiché, ou celui de la banque) contient ce nom sont proposées, sans tenir
compte des accents ni des majuscules. Une facture Boutique ne va donc pas sur
un prélèvement d'un autre organisme du même montant. Un début de nom qui ne
désigne pas un magasin (« Facture », « Ticket », « Reçu »…) est ignoré. Il reconnaît aussi un achat
<b>payé en 3 ou 4 fois</b> (frais compris) et un <b>seul débit</b> qui paie
plusieurs factures du même jour. Rien n'est joint sans votre coche : quand
plusieurs opérations conviennent, vous choisissez dans la liste. Une facture
sans proposition se joint à la main, par le clic droit. Une facture déjà jointe
est reconnue, même renommée.</p>
<p><b>Suppression.</b> Une opération supprimée garde ses factures tant que
<b>« ↩ Annuler la suppression »</b> reste possible ; au lancement suivant de
Pécule, leurs copies partent dans la réserve <code>pieces\\retirees\\</code>,
où elles attendent environ 13 mois (voir « Sauvegarde des données »).</p>

<h3>Budget</h3>
<p>Définissez un budget mensuel par catégorie. Les barres de progression
deviennent vertes (&lt; 85 %), oranges (&lt; 100 %) ou rouges (dépassement)
selon votre consommation pour la période sélectionnée. Le pourcentage est
écrit à droite de la barre : en orange quand le budget approche de sa limite,
en rouge et en gras quand il est dépassé.</p>
<p>Sur une année, le budget comparé est le budget mensuel multiplié par le
nombre de mois <b>réellement couverts</b> par des opérations : en juillet,
l'année en cours compte pour 7 mois de budget, pas 12.</p>
<p>Les dépenses sont comptées à leur <b>date d'achat</b>, quel que soit le
sélecteur « Date » en haut de l'écran : un achat par carte reste dans le mois
où vous l'avez fait, même si votre banque le débite le mois suivant. Un budget
répond à « qu'ai-je dépensé&nbsp;? », pas à « qu'a prélevé la banque&nbsp;? ».
Le bandeau d'alerte du Bilan suit la même règle.</p>
<p><b>Les remboursements viennent en déduction.</b> Classez un remboursement
dans la catégorie de l'achat : un achat de 60 € remboursé 30 € compte pour
30 € dans le budget. Un mois où la catégorie a plus reçu que dépensé compte
pour 0, jamais moins. Le rapport mensuel et le bandeau « Budget dépassé »
suivent la même règle, comme le Bilan pour son taux d'épargne, ses graphiques
et ses listes : un remboursement n'y est pas un revenu. Si une catégorie a
reçu plus qu'elle n'a dépensé sur la période, l'excédent y compte comme un
revenu. Attention : un <b>virement</b> reçu d'un autre de vos
comptes n'est pas un remboursement — classez-le en
<code>Virements internes</code>, sinon il effacerait les dépenses de la
catégorie.</p>
<p>Ce bandeau — « Budget dépassé… » en haut du Bilan — <b>suit la période
choisie</b> en haut de l'écran : sur « Août 2026 » il montre ce qui a été
dépassé en août, et le dit (« Budget dépassé en août 2026 »). Sur une année ou
« Toute la période », il revient au <b>mois en cours</b> : un budget mensuel ne
se juge qu'au mois.</p>
<p>Pour modifier le budget mensuel d'une catégorie, double-cliquez sur sa
ligne, ou choisissez-la puis cliquez sur <code>✏️ Modifier le budget…</code>.
Le tableau ne montre que les catégories qui ont un budget ou des dépenses sur
la période : pour budgéter une autre catégorie — ou la première, sur une base
neuve —, cliquez sur <code>➕ Ajouter un budget…</code> ; Pécule vous demande
alors la catégorie, puis le montant.</p>

<h3>Catégories</h3>
<p>Vue par catégorie, avec le détail de chacune : à gauche la liste des catégories
(nombre d'opérations et total), à droite les opérations détaillées de la
catégorie sélectionnée, avec leur seule date de valeur. Le bouton « 🏷️ Recatégoriser toutes ces opérations… »
déplace en masse toutes les opérations d'une catégorie vers une autre.</p>
<p><b>À quelle date ces totaux sont comptés</b> — une ligne sous le tableau le
rappelle. Cet écran suit le sélecteur « Date » du haut : réglé sur « date de
valeur », il range un achat par carte dans le mois où la banque l'a prélevé.
L'écran <b>Budget</b>, lui, compte toujours à la <b>date d'achat</b> : les deux
écrans peuvent donc afficher des totaux différents pour le même mois — 250,00 €
en Shopping d'un côté, 0,00 € de l'autre, si tout venait du lot de la carte du
mois précédent. Aucun des deux ne se trompe : l'un dit ce qui est sorti du
compte, l'autre ce que vous avez dépensé. Passer le sélecteur en « date
d'opération » les fait coïncider. L'avertissement ne s'affiche que si votre
carte est à débit différé — sinon les deux dates se confondent.</p>
<p>Le bouton « <b>Catégories proposées…</b> », sous la liste, sert à écarter
des menus déroulants les catégories dont vous ne vous servez pas : si vous
n'avez ni animaux ni épargne, inutile de les voir à chaque saisie. Rien n'est
supprimé — décocher puis recocher les fait revenir. Une catégorie déjà
utilisée par des opérations ne peut pas être masquée, et « Non classé » et
« Transaction exclue » restent toujours proposées : elles font marcher le
logiciel.</p>

<p><b>Vos propres catégories.</b> Les 17 livrées ne sont pas une liste fermée :
dans le formulaire d'une opération, le champ <b>Catégorie</b> s'écrit
librement. Tapez « Animaux », « Vacances » ou « Travaux » à la place d'un choix
de la liste, et la catégorie est créée : elle apparaît ensuite dans tous les
menus, reçoit sa couleur et peut recevoir un budget mensuel comme les autres.</p>

<h3>Prévisionnel</h3>
<p>Déclarez vos opérations récurrentes (loyer, abonnements, salaire…) en
précisant la fréquence (hebdomadaire, toutes les deux semaines, mensuelle,
trimestrielle ou annuelle) et la date de début. Une <b>date de fin</b> est
facultative : laissée à « (aucune) », la récurrence continue ; sa flèche ouvre un
calendrier sur le mois en cours. Pécule calcule automatiquement les <b>12 prochains mois</b> de
prévisions avec totaux recettes / dépenses / net. Une échéance <b>déjà saisie
ou passée en banque</b> quitte la liste : elle n'est pas comptée deux fois.</p>
<p>Une échéance qui <b>ne passera pas cette fois-ci</b> (un péage sans
passage ce mois-là, un abonnement suspendu) se saute : choisissez-la dans la
liste des prévisions, puis <b>⏭ Sauter cette échéance</b>. Elle sort des
sorties à venir et du solde prévu ; les suivantes restent attendues. Elle reste
visible, en italique, et le même bouton la <b>rétablit</b>. Les échéances du mois
en cours déjà en retard figurent aussi dans cette liste, pour pouvoir être
sautées. Supprimer une échéance prévue ⏳ dans les Opérations pose la même
question.</p>

<h3>📅 Générer les échéances du mois</h3>
<p>Le bouton <b>📅 Générer les échéances du mois</b> (écran Prévisionnel)
transforme ces prévisions en <b>vraies opérations</b> pour le mois de votre
choix : vous voyez d'un coup d'œil tout ce qui doit encore entrer sur le compte
ou en sortir, sans le saisir ligne par ligne.</p>
<p>Les opérations ainsi créées sont <b>non pointées</b> : elles apparaissent
dans la liste et dans « ce qui est prévu », mais <b>ne comptent pas dans le
solde en banque</b> tant que vous ne les avez pas pointées (clic sur la colonne
« P »). C'est le même principe qu'un budget tenu sur papier : on inscrit
d'avance ce qui doit sortir, on coche au fur et à mesure.</p>
<p>L'assistant montre <b>toutes</b> les échéances du mois, mais grise celles
auxquelles une opération correspond déjà — elles ne sont jamais recréées. Une
échéance dont la date est déjà passée est affichée sans être pré-cochée :
vérifiez qu'elle n'est pas simplement en attente d'import avant de la créer.</p>
<p><b>Rappel à l'ouverture.</b> À la première ouverture de chaque mois, s'il
manque des échéances, Pécule le dit : « Vous avez 3 échéances pour novembre
qui ne sont pas encore enregistrées », avec leur liste. <b>Voir et créer…</b>
ouvre cet assistant, où vous cochez celles à créer ; <b>Plus tard</b> ne crée
rien. Rien n'est jamais enregistré tout seul, et la question n'est posée
qu'une fois par mois et par compte. Sans Prévisionnel, elle n'apparaît
jamais.</p>
<p>Dans la liste des opérations, ces échéances portent le symbole <b>⏳</b> dans
la colonne « P » ; le filtre <b>Pointage → Échéances prévues</b> les isole.</p>

<h3>⏳ Le rattachement à l'import</h3>
<p>Au prochain import de relevé, chaque échéance ⏳ est <b>complétée</b> par la
ligne réelle de la banque au lieu d'être doublonnée : date et montant réels,
libellé d'origine et référence bancaire, pointage si le relevé confirme le
passage. Votre libellé et votre catégorie sont conservés (ils sont plus
lisibles que ceux de la banque).</p>
<p>Le rattachement tolère <b>7 jours d'écart</b> — un prélèvement annoncé le 10
peut tomber le 12 — et fonctionne de deux façons : même montant au centime
près, ou libellé concordant (pour les factures dont le montant varie,
électricité ou téléphone). Au-delà, rien n'est deviné : la ligne est importée
normalement et vous obtenez deux lignes, à corriger avec 🔍 Chercher les doublons.</p>
<p>La case <b>⏳ Échéance prévue</b> existe aussi dans le formulaire d'une
opération : cochez-la pour toute saisie faite d'avance (remboursement annoncé,
virement attendu) afin qu'elle profite du même rattachement.</p>

<h3>📊 Les chiffres sur les graphiques</h3>
<p>Sur le Bilan, l'<b>évolution sur 12 mois</b> montre toujours douze colonnes,
quelle que soit la période choisie en haut : sur un seul mois, il n'y aurait
qu'une barre, et un graphique d'une barre n'apprend rien. La période déplace la
fenêtre au lieu de la réduire :</p>
<ul>
  <li><b>un mois choisi</b> — les douze mois qui s'achèvent sur lui, pour le
      situer dans sa propre histoire ;</li>
  <li><b>une année</b> — ses douze mois, de janvier à décembre ;</li>
  <li><b>toute la période</b> — les douze derniers mois.</li>
</ul>
<p>Les bornes exactes sont rappelées dans le <b>titre</b> du cadre
(« Évolution sur 12 mois — d'octobre 2025 à septembre 2026 ») : sur douze colonnes, les
libellés de l'axe n'ont la place que du mois. À douze barres, les montants ne
sont plus écrits à l'intérieur — ils ne tiendraient pas ; ils réapparaissent
si votre historique compte moins de six mois.</p>
<p>Pour la <b>répartition des dépenses</b>, le montant de chaque catégorie est
indiqué dans la <b>légende</b>, à droite du camembert — écrit autour des parts,
il se chevaucherait et masquerait les noms de catégories.</p>
<p>La <b>courbe du solde en fin de mois</b> couvre les mêmes douze mois. En
<b>trait plein</b>, le solde constaté à la fin de chaque mois écoulé (solde de
départ plus les opérations pointées, comme le solde bancaire réel) ; en
<b>pointillés</b>, le solde prévu pour le mois en cours et les suivants — le
même calcul que le bandeau du mois, opérations à venir et échéances du
Prévisionnel comprises. Si le compte passe à découvert un de ces mois, une
<b>ligne rouge</b> marque le zéro. Le survol d'un point donne le montant exact.
Avant la date de départ, aucun point n'est tracé : le solde n'y est pas
connu.</p>

<h3>↕️ Trier les tableaux</h3>
<p>Dans les écrans <b>Opérations</b>, <b>Catégories</b>, <b>Budget</b> et
<b>Prévisionnel</b> — ainsi que dans la fenêtre des sous-catégories et dans la
recherche globale — <b>cliquez sur le titre d'une colonne</b> pour trier dessus. Un
second clic inverse l'ordre ; une petite flèche indique la colonne active.</p>
<p>Le tri porte sur les <b>valeurs</b> et non sur le texte : les dates se
classent dans l'ordre du calendrier et les montants du plus grand au plus
petit. Cliquer sur « Débit » range donc vos plus grosses dépenses en tête.
Le tri choisi est conservé quand vous changez de filtre ou de période.
Dans l'écran <b>Opérations</b>, il est aussi retenu à la fermeture : si vous
préférez les opérations les plus récentes en bas, cliquez une fois sur
« Date valeur » et Pécule s'en souviendra.</p>

<h2>4. Période et mode date</h2>
<p>La barre <b>Période</b> en haut de la fenêtre filtre tous les écrans, sauf
Prévisionnel : elle y est grisée, et le dit au survol. Seule exception : une
<b>période au choix</b> (bouton <b>📅 Du … au …</b>) posée dans l'écran
Opérations y remplace la barre jusqu'à ce que vous reveniez à celle-ci. Les sous-catégories et
les règles automatiques valent pour tout l'historique.
Elle se lit <b>‹ année mois ›</b> : la première liste choisit l'année (ou
« Toute la période », tout l'historique), la seconde le mois dans cette
année (ou « Toute l'année »).</p>
<p>Les deux <b>flèches</b> qui les encadrent reculent et avancent d'un cran sans
ouvrir de liste : d'un mois si vous affichez un mois, d'une année si vous
affichez une année. Elles <b>se grisent</b> quand il n'y a plus rien de ce côté,
et le menu des mois se grise sur « Toute la période », qui est à cheval sur
toutes les années. En changeant d'année, le mois affiché est conservé s'il
existe là-bas — pratique pour comparer un même mois d'une année sur l'autre.</p>
<p>Le bouton <b>Ce mois-ci</b> ramène au mois en cours en un clic ; il est grisé
quand vous y êtes déjà. Au clavier : <code>Ctrl+←</code> mois précédent,
<code>Ctrl+→</code> mois suivant, <code>Ctrl+Origine</code> mois en cours (dans
une zone de saisie, <code>Ctrl+←</code> et <code>Ctrl+→</code> gardent leur rôle
habituel : sauter d'un mot). Le <b>Rapport du mois</b> (bouton <b>🖨 Imprimer…</b>) a le même sélecteur, sans
« Toute la période » ni « Toute l'année » puisqu'il porte sur un seul mois.</p>
<p>L'application <b>s'ouvre toujours sur le mois en cours</b> : elle ne se
souvient pas de la période que vous consultiez la fois précédente, pour ne pas
vous faire prendre de vieux chiffres pour ceux du mois courant. Si le mois en
cours ne porte encore aucune opération, elle ouvre sur « Toute la période »
plutôt que sur un écran vide.</p>
<p>Le sélecteur <b>Date</b> à côté contrôle la chronologie :</p>
<table>
  <tr><th>Mode</th><th>Quand l'utiliser</th></tr>
  <tr><td><b>Date d'opération</b></td>
      <td>Vision budget : l'achat compte le jour où il a eu lieu</td></tr>
  <tr><td><b>Date de valeur</b></td>
      <td>Solde réel : l'achat compte le jour où la banque débite</td></tr>
</table>
<p>Important pour les <b>cartes à débit différé</b> : un achat fait fin mai
peut n'être débité qu'en juin. Le mode « Date valeur » est nécessaire pour
retrouver à l'euro près le solde de votre relevé bancaire. La tuile
<b>« 💼 Solde bancaire réel (pointé) »</b> du Bilan, elle, utilise la date de valeur dans
tous les cas : passer en « Date d'opération » ne le fait plus gonfler de
l'encours carte pas encore prélevé.</p>
<p>Deux écrans ignorent ce sélecteur, chacun dans son sens : la tuile ci-dessus,
toujours en date de valeur, et l'écran <b>Budget</b> (avec le bandeau d'alerte
du Bilan), toujours en <b>date d'achat</b> — sinon le prélèvement groupé du mois
suivant ferait déborder ses budgets.</p>
<p>Sur un compte dont la carte est à <b>débit différé</b> (Pécule le reconnaît
à vos relevés), quand vous saisissez une opération de type <b>Carte bancaire</b>,
la <b>date de valeur</b> est proposée d'après vos <b>achats carte précédents</b> :
le jour où votre banque prélève d'habitude, et le mois où partent d'habitude les
achats faits ce jour-là du mois (à défaut d'historique, le <b>4 du mois
suivant</b>). Sur une carte à débit
immédiat, elle reste celle de l'achat. Vous pouvez la corriger : dès que vous
la modifiez vous-même, Pécule ne la recalcule plus — sauf si vous changez
ensuite le <b>type</b> ou le <b>sens</b> de l'opération, car la règle de calcul
n'est alors plus la même. Corriger un type saisi par erreur remet donc la date
de valeur d'aplomb, y compris sur une opération déjà enregistrée.</p>
<p>Dans tous les champs de montant, le <b>point</b> du pavé numérique et la
<b>virgule</b> donnent le même résultat : « 12.50 » comme « 12,50 » valent
12,50&nbsp;€.</p>
<div class="tip"><b>Votre carte n'est pas à débit différé ?</b> Alors ce
bandeau ne s'affiche pas du tout, et c'est normal : sur une carte à débit
immédiat, l'achat sort du compte le jour même. Il n'y a donc rien « à
débiter » plus tard, et le verdict, en tête du bandeau du mois, répond déjà à
la question. Pécule le reconnaît tout seul, sans réglage : il regarde si vos
opérations par carte portent une date de valeur postérieure à la date d'achat.
Pour la même raison, la <b>saisie</b> d'un achat par carte ne décale la date de
valeur que si votre compte montre déjà du débit différé.</div>

<h3>Le verdict, en haut de page</h3>
<p>Sous les quatre tuiles, la première ligne du bandeau du mois répond à la seule question qu'on se pose en
ouvrant l'application : <b>est-ce que je passe le mois ?</b> « Septembre 2026 :
le compte finit le mois à −120,00 €, négatif à partir du 13/09/2026
(−30,00 € après “Électricité”). Au plus bas : −250,00 € le 05/10/2026. »
Le bandeau est vert quand le compte tient, rouge sinon.</p>
<p>Elle <b>suit la période choisie</b> en haut de l'écran, en changeant de
temps avec elle : sur un mois clos elle se met au passé (« Août 2026 : le compte
a fini le mois à 100,00 €. Au plus bas : −300,00 € le 01/08/2026 »), sur un mois
à venir elle annonce ce qui est déjà prévu, et sur le mois en cours elle reste
un verdict pour agir. Une année ou « Toute la période » ne désignent aucun mois :
le bandeau revient alors au mois en cours.</p>
<p><b>Pourquoi le jour et pas seulement le total.</b> Un creux vient souvent du
<b>calendrier</b>, pas du niveau de dépenses : un prélèvement (le lot de la
carte, un loyer, un crédit) peut tomber quelques jours avant l'arrivée du salaire
ou de la pension. Un mois peut finir à l'équilibre en étant passé dans le rouge
au milieu.</p>
<p>Le calcul part du solde en banque d'aujourd'hui et applique, jour après jour,
tout ce qui doit encore passer sur <b>45 jours</b> — assez pour couvrir le
prélèvement carte du mois suivant et la remontée derrière. Il ne compte que ce
qui est <b>connu</b> : vos opérations enregistrées et les échéances du
Prévisionnel. Les achats que vous ferez d'ici là creuseront le trou d'autant.</p>
<p>Le bandeau <b>« 💳 Encours carte bancaire »</b> du Bilan reprend les deux
chiffres de votre espace bancaire, pour pouvoir les comparer directement :</p>
<ul>
  <li><b>Déjà annoncé par la banque</b> — les achats qu'elle a déjà rattachés
      au prélèvement à venir. Ce sont vos opérations <b>pointées</b> : c'est le
      montant que votre banque annonce pour le prochain prélèvement de la carte.</li>
  <li><b>Opérations en cours</b> — faites, mais pas encore passées chez la
      banque (non pointées). Ce peut être un achat comme un
      <b>remboursement</b>.</li>
  <li><b>Total des achats à débiter</b> — ce qu'il reste à payer par la carte,
      toutes échéances confondues.</li>
</ul>
<p>Le <b>titre du bandeau</b> donne en grand le montant prévu au prochain
prélèvement de la carte. <b>Au bout du bandeau</b> ne figurent que les
<b>paiements en plusieurs fois</b>, avec leurs échéances (« Boutique — 3 ×
50,00 €, du 04/01 au 04/03 ») ; s'il n'y en a pas, rien ne s'y affiche.</p>
<p><b>Ce que le mois laisse, au survol du bandeau.</b> Une phrase dit ce que
votre compte aura en fin de mois une fois tout payé, moins les achats déjà
passés à la carte : « Solde prévu fin de mois 250,00 € moins 200,00 € déjà
passés à la carte — il reste 50,00 € », ou « il manque 400,00 € ». Tant
qu'aucun achat du mois n'est passé à la carte, elle dit simplement « À la fin
du mois, il reste 250,00 € ». Le même survol donne le reste du détail : nombre
d'opérations du prélèvement, tendance « à ce rythme » (à partir du 10 du mois),
bilan du mois précédent, solde incluant les opérations carte en cours. Tout se
met à jour dès qu'une dépense est enregistrée, modifiée ou supprimée.</p>
<p><b>Clic droit sur le bandeau</b> : une fenêtre liste les opérations carte,
« Annoncée par la banque » puis « En cours » ; le total du prochain prélèvement
y est en gras. Les échéances suivantes d'un paiement en plusieurs fois viennent
en dernier, avec leur date de prélèvement, et leur total à part, en petit.</p>
<p><b>Pourquoi une phrase et non un chiffre.</b> Un quatrième bloc, « Reste
pour la carte », affichait ce montant jusqu'à la version 1.30.7. Il ne
descendait jamais sous zéro : un mois qui finissait dans le rouge montrait
<b>0,00 €</b> — vrai, mais trompeur, car il ne reste alors rien pour aucune
dépense, carte ou pas. Un bloc de chiffre à côté de trois autres se lit comme
un budget encore disponible ; la phrase, elle, ne peut pas être lue de
travers.</p>
<p><b>Les achats se comptent sur le mois de l'achat</b>, pas sur celui du
prélèvement. Le lot d'un mois part au début du mois suivant : il reste l'encours du
mois où vous avez dépensé. C'est pourquoi « Total des achats à débiter » et
ce que le mois laisse ne reposent pas sur les mêmes opérations.</p>
<p><b>Le bandeau suit la période choisie en haut.</b> Sélectionnez « Août 2026 »
et il montre l'encours d'août : ses achats, ce qu'il restait, et la date à laquelle
la banque l'a prélevé. Les deux premiers chiffres disparaissent alors — plus rien
n'est « en attente » sur un mois passé — et le bandeau annonce qu'il est en
consultation. Sur une année ou « Toute la période », qui ne désignent aucun mois,
il revient au mois en cours : un encours de carte ne se juge qu'au mois.</p>
<p><b>Le verdict du mois écoulé</b> est rappelé sous les chiffres : « Mois
précédent — août 2026 : 600,00 € dépensés à la carte, il a manqué 150,00 € une
fois tout payé », ou « il restait 400,00 € ». Le 1<sup>er</sup> du mois, il
bascule tout seul sur le mois qui vient de finir : plus besoin d'aller le
chercher.</p>
<p><b>À partir du 10 du mois</b>, une estimation s'ajoute : « À ce rythme :
environ 750,00 € à la carte d'ici la fin du mois ». Avant le 10, le bandeau se
tait — une seule grosse course en début de mois ferait annoncer n'importe quoi.
Et même après, ce n'est qu'une projection : le chiffre sûr reste ce qui est déjà
dépensé.</p>
<p>Pour voir la <b>tendance</b> sur plusieurs mois, c'est le graphique
<b>« Évolution sur 12 mois »</b> plus bas qu'il faut regarder : il compare
revenus et dépenses mois par mois.</p>
<p><b>Un remboursement par carte ne réduit jamais l'encours</b> : la banque le
porte directement au compte courant, il n'attend pas le prélèvement groupé.
C'est pourquoi il n'entre pas dans le total à débiter, et pourquoi le
formulaire ne lui propose pas de date de valeur différée — sa date de valeur
suit la date de l'opération.</p>
<p>La ligne sous ces chiffres donne le <b>solde incluant les opérations carte
en cours</b>. Si votre espace bancaire affiche lui aussi un solde qui tient
compte des opérations carte en cours, les deux doivent être identiques — sinon,
il manque une opération dans l'application (ou un pointage).</p>

<h3>Le bandeau « 🗓 Ce mois-ci »</h3>
<p>Sous le verdict, dans le même bandeau, la ligne « 🗓 Ce mois-ci » répond à la
question : <b>que reste-t-il à passer avant la fin du mois ?</b> Où en sera le
compte le dernier jour, c'est le verdict juste au-dessus qui le dit. C'est la lecture d'un
budget mensuel tenu sur papier — le solde en banque d'un côté, ce qui doit
encore tomber de l'autre. Il additionne les opérations déjà enregistrées dont le
débit est à venir et les échéances de votre écran <b>Prévisionnel</b> qui
n'ont pas encore d'opération correspondante. Rien n'est compté deux fois.</p>
<ul>
  <li><b>Sorties à venir (hors carte)</b> — prélèvements et dépenses attendus
      jusqu'au dernier jour du mois.</li>
  <li><b>Entrées à venir</b> — salaires, pensions, virements et remboursements
      attendus d'ici là.</li>
</ul>
<p>« Entrées » et « Sorties » désignent l'argent qui arrive sur le compte ou
en part, quel qu'il soit (un remboursement est une entrée). « Revenus » et
« Dépenses », dans les graphiques et le taux d'épargne, sont réservés à
l'analyse de votre budget.</p>
<p>Le solde du dernier jour — solde en banque aujourd'hui, moins les sorties à
venir, plus les entrées à venir — n'a plus de case à lui : le verdict le
donne en gras, juste au-dessus. Il figurait aux deux endroits jusqu'à la
version 1.40.4.</p>
<p>La fenêtre <b>commence au 1er</b> du mois et s'arrête à son dernier jour.
Une échéance du 5 qui n'est toujours pas passée reste donc comptée — c'est bien
ce qu'on veut d'un budget mensuel. Au survol du bandeau, l'application rappelle combien de ces lignes
sont des <b>échéances déjà saisies ⏳</b> : les autres viennent du Prévisionnel
et n'existent pas encore dans vos opérations.</p>
<p>Ce qui est déjà pointé et passé n'y figure pas : c'est déjà dans le solde en
banque, le compter ici le compterait deux fois.</p>
<p>Comme les autres bandeaux, il <b>suit la période choisie</b>. Sur un mois
clos, il ne montre plus ce qui « reste à passer » — il n'y a plus rien à
attendre — mais <b>ce qui est passé</b> : le titre le dit (« AOÛT 2026 — ce qui
est passé »), les deux chiffres perdent leur « à venir » (« Sorties »,
« Entrées ») et le verdict donne le solde réellement constaté le dernier jour. Sur un
mois à venir, il montre ce qui est déjà prévu pour ce mois-là. Une année ou
« Toute la période » le ramènent au mois en cours.</p>
<p>La liste <b>« Prochaines échéances : »</b> nomme, une par ligne, les trois échéances qui arrivent, avec
leur date et leur montant — de quoi situer ce qui vient sans ouvrir le
Prévisionnel. Une échéance <b>en retard</b>, comptée dans les sorties à venir,
y figure aussi, marquée « (en retard) » ; si elle ne passera pas ce mois-ci,
sautez-la depuis le Prévisionnel. C'est elle qui reste à l'écran ; <b>le reste du détail apparaît
au survol du bandeau</b> : nombre de sorties et d'entrées, débit carte,
solde en banque du jour.</p>
<p>Le <b>débit carte</b> annoncé au survol est celui de votre relevé : il ne compte que les
achats que la banque a déjà rattachés au prélèvement (vos opérations
<b>pointées</b>). Une opération encore « en cours » — un remboursement, par
exemple — ne réduit pas ce prélèvement-ci : elle partira au suivant, et elle est
signalée à part.</p>
<p><b>Attention</b> : ce chiffre peut différer de celui que votre banque
annonce pour les opérations à venir. La banque n'annonce que
les prélèvements dont elle a <i>déjà reçu l'avis</i> ; l'application, elle,
connaît toutes vos échéances récurrentes. Le montant de l'application est donc
normalement plus élevé — ce n'est pas une erreur.</p>
<p>La qualité de cette projection dépend directement de votre écran
Prévisionnel : plus vos opérations récurrentes y sont à jour, plus le solde
prévu est fiable.</p>
<p class="tip">Un bandeau « Ce qui est prévu » projetait aussi le compte à
<b>15 jours</b>. Il a été retiré : son « solde au 22 » était un jalon
arbitraire, alors que le bandeau de verdict, en haut de page, donne le
<b>pire</b> moment — celui qui compte vraiment.</p>

<h2>5. Pointage et rapprochement</h2>
<div class="tip">💡 Le pointage est essentiel pour vérifier que vos opérations
correspondent bien à votre relevé bancaire (rapprochement bancaire).</div>
<p>Quand vous recevez votre relevé, ouvrez l'écran Opérations et cliquez sur
la colonne <b>P</b> de chaque ligne présente sur le relevé. La tuile
<b>« ✔ Reste à pointer »</b> du Bilan descend à mesure : à 0,00 €, tout le mois
est pointé, et la tuile « Mouvement du mois » d'à côté doit alors correspondre
à la variation de solde de votre relevé.</p>
<p>Gain de temps : si vos exports CSV contiennent une colonne <b>Pointage</b>
(« x » = opération passée en banque, comme chez BPCE), l'import pointe
automatiquement ces opérations — y compris celles déjà enregistrées, qu'il
confirme sans jamais dépointer ce que vous avez fait à la main.</p>

<p><b>Et si mon relevé n'a pas cette colonne ?</b> C'est le cas de la plupart
des banques. Les opérations importées sont alors <b>toutes pointées</b> : un
relevé ne contient que des opérations déjà passées en banque. Votre solde est
donc juste dès le premier import, sans un seul clic. Les fichiers OFX et QIF
suivent la même règle. Vous gardez la main : un clic sur la colonne
<b>P</b> dépointe une ligne, par exemple si vous constatez une erreur.</p>

<p><b>Pointer plusieurs lignes d'un coup.</b> Sélectionnez-les — clic sur la
première, <kbd>Maj</kbd>+clic sur la dernière, ou <kbd>Ctrl</kbd>+clic pour en
prendre à la carte, <kbd>Ctrl+A</kbd> pour toutes — puis appuyez sur la
<kbd>barre d'espace</kbd>, ou faites un <b>clic droit</b> : le menu propose
« Pointer ces N opérations » et « Dépointer ». La barre d'espace bascule :
elle pointe la sélection, ou la dépointe si tout est déjà pointé. La touche
<kbd>Suppr</kbd> supprime, elle aussi, toute la sélection — le nombre est
rappelé dans la question posée ; pour une seule opération, la question la
nomme (libellé, date, montant).</p>

<p><b>Dupliquer une opération.</b> Deux achats le même jour au même endroit ?
Clic droit sur la première, puis « 📋 Dupliquer… » : la fenêtre « Nouvelle
opération » s'ouvre déjà remplie (date, montant, libellé, type, catégorie,
note). Ajustez le montant si besoin, puis enregistrez. La copie n'est pas
pointée, et rien n'est enregistré si vous fermez la fenêtre sans valider.</p>

<p><b>Annuler une suppression.</b> Après une suppression dans la liste, un
bandeau orange rappelle combien d'opérations ont été supprimées et propose
« ↩ Annuler la suppression » : elles reviennent telles qu'elles étaient
(catégorie, pointage, note…). Le bandeau reste jusqu'à ce que vous le fermiez
(✕), que vous supprimiez autre chose ou que vous changiez de compte ; seule la
dernière suppression peut être annulée. Les suppressions faites ailleurs (outil
Doublons, suppression d'un compte) ne passent pas par ce bandeau.</p>

<p><b>Exporter vers Excel.</b> Le bouton <b>📤 Exporter</b> enregistre les
opérations <i>affichées</i> — période, recherche, filtres et tri compris — dans
un fichier CSV qui s'ouvre d'un double-clic dans Excel ou LibreOffice : dates
et montants y sont reconnus comme tels, prêts à trier ou additionner. Pratique
pour une déclaration, un dossier ou un tableur personnel. Si le fichier est
encore ouvert dans Excel, Windows refuse de l'écraser : fermez-le, ou choisissez
un autre nom.</p>

<p><b>Reclasser plusieurs lignes d'un coup.</b> Sélectionnez-les de la même
façon, faites un <b>clic droit</b> puis « Changer la catégorie de ces N
opérations… » : choisissez la catégorie (ou tapez-en une nouvelle) et, si vous
le souhaitez, la sous-catégorie. Laissée vide, la sous-catégorie actuelle est
effacée. Seules les lignes sélectionnées changent : vos règles auto restent
telles quelles.</p>

<p>Le filtre <b>Pointage → Non pointées</b> répond à la question
« que me reste-t-il à pointer ? » : il affiche <b>toutes</b> les opérations en
attente, sans se limiter à la période choisie en haut de la fenêtre — une ligne
oubliée le mois dernier ne peut donc pas passer inaperçue. Le compteur de droite
le rappelle en affichant « toute la période ». Les autres choix (Pointées,
Échéances prévues) restent, eux, bornés à la période affichée.</p>

<h2>6. Outils du bandeau de gauche</h2>
<p>Sous les cinq écrans (§&nbsp;3), le bandeau range les outils en deux
groupes, <b>Outils</b> et <b>Réglages</b>. Un bouton dont le nom finit par
« … » ouvre une liste. Le compte affiché se choisit tout en haut, dès qu'il
y a deux comptes (§&nbsp;2). <b>Importer un relevé</b> et <b>Nouvelle
opération</b> sont en haut de chaque écran, à droite de son titre.</p>
<table>
  <tr><th>Bouton</th><th>Fonction</th></tr>
  <tr><td>Soldes des comptes</td><td>Sous le choix du compte, dès qu'il y a deux comptes : le solde de chaque compte côte à côte, et leur total</td></tr>
  <tr><td>Rechercher</td><td>Recherche globale dans tout l'historique (<kbd>Ctrl+F</kbd>)</td></tr>
  <tr><td>Imprimer…</td><td>Ouvre les trois impressions ci-dessous, chacune avec un aperçu, l'impression et l'enregistrement en PDF</td></tr>
  <tr><td>&nbsp;&nbsp;Rapport du mois</td><td>Synthèse imprimable du mois : revenus, dépenses, budgets, plus grosses dépenses</td></tr>
  <tr><td>&nbsp;&nbsp;Opérations affichées</td><td>La liste de l'écran Opérations, avec la période et les filtres choisis</td></tr>
  <tr><td>&nbsp;&nbsp;Bilan avec graphiques</td><td>Le Bilan de la période choisie : tuiles, bandeaux, graphiques et listes</td></tr>
  <tr><td>Mes données…</td><td>Ouvre les outils ci-dessous, qui touchent au fichier de vos comptes</td></tr>
  <tr><td>&nbsp;&nbsp;Sauvegarde externe</td><td>Copie vos données sur une clé USB ou un disque externe, dans un dossier daté, et vérifie la copie (§&nbsp;8)</td></tr>
  <tr><td>&nbsp;&nbsp;Mettre au propre</td><td>Ouvre les cinq outils ci-dessous</td></tr>
  <tr><td>&nbsp;&nbsp;&nbsp;&nbsp;Nettoyer les catégories</td><td>Corrige l'écriture des noms (majuscules, accents) et propose, sans les cocher, des regroupements</td></tr>
  <tr><td>&nbsp;&nbsp;&nbsp;&nbsp;Suggérer des catégories</td><td>Propose une catégorie aux seules opérations « Non classé », d'après leur libellé</td></tr>
  <tr><td>&nbsp;&nbsp;&nbsp;&nbsp;Ranger les sous-catégories</td><td>Renomme, fusionne ou vide les sous-catégories de vos opérations</td></tr>
  <tr><td>&nbsp;&nbsp;&nbsp;&nbsp;Harmoniser les libellés</td><td>Regroupe les variantes d'un même commerçant (« LIDL 3193 », « lidl 3852 » → « Lidl »)</td></tr>
  <tr><td>&nbsp;&nbsp;&nbsp;&nbsp;Chercher les doublons</td><td>Détecte les doublons potentiels et ouvre une <b>liste de vérification à cocher</b> avant toute suppression</td></tr>
  <tr><td>&nbsp;&nbsp;Archiver</td><td>Met de côté les opérations anciennes : elles sortent des listes sans être supprimées (§&nbsp;7)</td></tr>
  <tr><td>&nbsp;&nbsp;Reprendre un fichier</td><td>Copie ici le <code>comptes.db</code> d'une ancienne installation (§&nbsp;9). N'apparaît que tant que cette installation est vide</td></tr>
  <tr><td>Règles auto</td><td>Les règles qui classent toutes seules les opérations importées, d'après leur libellé</td></tr>
  <tr><td>Mes comptes</td><td>Ajouter, renommer, supprimer un compte bancaire, et <b>ranger la liste</b> — le compte du haut est celui qui s'ouvre au lancement</td></tr>
  <tr><td>Paramètres</td><td>Solde de départ et date initiale <b>du compte affiché</b> ; apparence claire ou sombre, pour tous les comptes. Dans la partie « Avancé » : <b>Exporter vers une autre installation</b> et <b>Fusionner un export</b>, pour transférer ou fusionner deux installations</td></tr>
  <tr><td>Aide…</td><td>Ouvre les trois aides ci-dessous</td></tr>
  <tr><td>&nbsp;&nbsp;Notice</td><td>Ce mode d'emploi et le glossaire</td></tr>
  <tr><td>&nbsp;&nbsp;Votre avis</td><td>Signaler un problème ou proposer une idée : ouvre un court questionnaire dans votre navigateur. Pécule, lui, n'envoie rien</td></tr>
  <tr><td>&nbsp;&nbsp;Mise à jour</td><td>Affiche votre version et ouvre, dans votre navigateur, la page de la dernière version ou son installeur (§&nbsp;9). Pécule ne se connecte à rien : c'est vous qui comparez les numéros</td></tr>
  <tr><td>À propos</td><td>Tout en bas du bandeau, à côté de « Quitter » : ouvre la fenêtre « À propos de Pécule » (version, licence, bouton « Page du projet sur GitHub » qui ouvre la page dans votre navigateur) ; son bouton « À propos de l'auteur » montre le portrait, le pseudo public et le département</td></tr>
  <tr><td>Quitter</td><td>Tout en bas, à droite : ferme Pécule, comme la croix de la fenêtre (raccourci <kbd>Ctrl+Q</kbd>). Une saisie en cours non enregistrée vous est d'abord signalée</td></tr>
</table>

<h3>Ranger les sous-catégories</h3>
<p>Cet outil, dans <b>Mes données… › Mettre au propre</b>, ouvre la liste des
sous-catégories dans sa propre fenêtre. Gérez les sous-catégories de façon transversale : tri par fréquence d'usage,
<b>fusion</b> de variantes, <b>renommage</b> en masse et nettoyage des
sous-catégories vides ou rarement utilisées.</p>

<h3>Règles auto</h3>
<p>Bouton de la partie <b>Réglages</b> du bandeau de gauche : la liste des
règles s'ouvre dans sa propre fenêtre. Les règles automatisent la catégorisation des opérations futures.
Trois façons d'en créer :</p>
<ul>
  <li>Cocher <b>« Mémoriser »</b> dans le formulaire d'une opération</li>
  <li>Bouton <b>➕ Nouvelle règle</b> dans la fenêtre des règles</li>
  <li><b>Suggérer des catégories</b>, dans <b>Mes données… › Mettre au propre</b> (suggestions automatiques)</li>
</ul>
<p>Le motif d'une règle est cherché dans le libellé, le libellé d'origine de la
banque, la référence et les <b>informations du relevé</b> (la note) : quand un même
organisme verse sous un seul libellé deux choses différentes (une rente et des
remboursements de soins, par exemple), un motif tiré des informations, comme
« FRAIS MEDICAUX », les distingue. Si plusieurs règles conviennent, la plus longue
l'emporte.</p>
<p>Une règle doit avoir une <b>catégorie</b> : c'est celle qu'elle donnera aux
opérations reconnues. Dans les formulaires, la case Catégorie s'ouvre vide
— rien n'est choisi à votre place. Une opération enregistrée sans catégorie
est rangée dans « Non classé » ; une règle sans catégorie, elle, n'est pas
créée.</p>
<p>Le bouton <b>🔄 Appliquer aux opérations existantes</b> passe vos règles
sur tout l'historique, mais ne range que les opérations encore
« Non classé » : une opération qui a déjà une catégorie, par exemple
corrigée à la main, la garde toujours. Pour changer la catégorie d'une
opération déjà classée, modifiez-la dans Opérations.</p>
<p>Pour supprimer une règle : sélectionnez-la et utilisez le bouton 🗑,
la touche <kbd>Suppr</kbd> ou le clic droit. Pour la modifier : double-clic
ou bouton ✏️.</p>

<h3>Recherche globale (<kbd>Ctrl+F</kbd>)</h3>
<p>Recherche dans <b>tout l'historique</b>, quelle que soit la période choisie : libellé,
note, catégorie, montant ou date. Les montants peuvent être tapés comme à l'écran :
<code>-45,30 €</code> fonctionne (le signe et le € sont ignorés). Plusieurs mots =
tous requis. Le menu <b>Dans</b> limite la recherche au libellé seul ou à la
note seule. Pour modifier une opération : double-cliquez sur le résultat, ou
choisissez-le puis appuyez sur <kbd>Entrée</kbd> ou cliquez sur <b>✏ Modifier…</b>.
Au-delà de 500 résultats, seuls les 500 plus récents sont affichés, et un tri
par colonne ne porte que sur eux : le bas de la fenêtre le rappelle ; précisez
la recherche pour voir les autres. Le bouton
<b>🖨 Imprimer…</b> ouvre l'aperçu du résultat, d'où l'imprimer ou l'enregistrer
en <b>PDF</b> ; au-delà de 500 opérations, la feuille le signale.</p>

<h3>✏️ Correcteur d'orthographe de la note</h3>
<p>Dans les fenêtres d'opération et de virement, la case <b>Note</b> souligne
d'une vague rouge les mots qu'elle ne connaît pas. Un <b>clic droit</b> sur un
mot souligné propose jusqu'à cinq corrections, puis deux choix :
<b>Ajouter au dictionnaire</b> (le mot ne sera plus jamais souligné) et
<b>Ignorer</b> (jusqu'à la fermeture de Pécule). Les mots déjà présents dans
vos libellés, catégories et sous-catégories, les noms de vos comptes, les
sigles (« EDF »), les nombres et les mots de moins de trois lettres ne sont
jamais soulignés. Le correcteur ne fait que signaler : rien n'est corrigé
sans votre clic, et la note s'enregistre telle que vous l'avez tapée. Il ne
connaît pas la grammaire : un vrai mot mal employé (« mutuel » pour
« mutuelle ») n'est pas signalé.</p>

<h3>Imprimer</h3>
<p>Le bouton <code>Imprimer…</code> du bandeau de gauche propose trois
impressions. Chacune s'ouvre sur un <b>aperçu</b>, d'où vous pouvez
<b>imprimer</b> ou enregistrer en <b>PDF</b> (le fichier est proposé dans votre
dossier Documents). La feuille reste sur fond blanc,
même en mode sombre, et se lit aussi en noir et blanc : les débits gardent leur
signe « - », et « pointée » est écrit en toutes lettres.</p>
<p><b>📋 Opérations affichées</b> imprime la liste de l'écran Opérations
<b>telle qu'elle est affichée</b>, dans le même ordre. Pour choisir quoi
imprimer, réglez d'abord l'écran :</p>
<ul>
  <li><b>un mois</b> ou <b>une année</b> : choisissez-les dans la période en
      haut de la fenêtre (« Toute l'année » pour l'année entière) ;</li>
  <li><b>d'une date à une autre</b> : bouton <b>📅 Du … au …</b> de l'écran
      Opérations ;</li>
  <li><b>les opérations non pointées</b> : filtre <b>Pointage</b> sur « Non
      pointées ». Comme à l'écran, elles sont prises sur toute la période ;</li>
  <li>les autres filtres (catégorie, type, sens, recherche et son menu
      <b>Dans</b>) s'appliquent aussi.</li>
</ul>
<p>Le haut de la feuille rappelle la période et les filtres utilisés ; le bas
donne le total des débits, des crédits et le mouvement.</p>
<p><b>🏠 Bilan avec graphiques</b> imprime le Bilan de la période choisie en
haut de la fenêtre (un mois, une année ou toute la période) : les quatre
tuiles, les bandeaux du mois, les graphiques et les trois listes. Il est
toujours imprimé en couleurs claires, même si l'écran est en mode sombre, et
le détail des bandeaux, qu'à l'écran on lit au survol, y est écrit en entier.
Les rappels propres à l'écran (sauvegarde, solde de départ) n'y figurent
pas.</p>
<p><b>📄 Rapport du mois</b> génère une synthèse du mois choisi (soldes, budgets, dépenses par catégorie,
plus grosses dépenses) que vous pouvez <b>imprimer</b> ou enregistrer en <b>PDF</b>.
Il s'ouvre sur la période choisie en haut de la fenêtre : le mois affiché, ou,
pour « Toute l'année », le dernier mois de cette année (le mois en cours pour
l'année actuelle). La liste <b>Mois</b> du rapport permet d'en changer.</p>

<h2>7. Archiver les opérations anciennes</h2>
<p>Au bout de quelques années, les listes s'allongent et le choix des périodes
devient interminable. L'outil <code>Archiver</code> (bandeau de gauche, liste <b>Mes données…</b>) met
de côté les opérations les plus anciennes.</p>
<ul>
  <li><b>Rien n'est supprimé.</b> Les opérations archivées restent dans vos
      données : elles sortent seulement des listes, des graphiques, des
      périodes proposées et des outils (harmonisation, doublons, recherche).</li>
  <li><b>Le solde ne bouge pas d'un centime.</b> Le total des opérations
      archivées rejoint le solde de départ, qui se décale au lendemain de la
      date de coupure — exactement comme une banque qui ouvre un nouveau
      relevé sur un solde reporté.</li>
  <li><b>La date proposée</b> est la fin de la dernière année entièrement plus
      vieille que trois ans : les années restent entières, donc comparables.
      Vous pouvez la changer.</li>
  <li><b>Plusieurs comptes à la fois</b> : cochez ceux que vous voulez
      archiver, la fenêtre annonce combien d'opérations sont concernées.</li>
  <li><b>Une opération saisie ou importée plus tard, à une date déjà
      archivée</b>, reste visible et compte normalement dans le solde.</li>
  <li><b>Pour les revoir</b> : la case <b>Voir les archives</b>, en haut de la
      fenêtre, apparaît dès qu'il y en a. Elle les réaffiche toutes, avec le
      solde de départ d'origine.</li>
  <li><b>Pour tout rétablir</b> : le bouton <b>↩ Tout rétablir</b> de la même
      fenêtre remet les opérations à leur place, comme si de rien n'était.</li>
</ul>

<h2>8. Sauvegarde des données</h2>
<p>Toutes vos données restent sur votre ordinateur, dans un fichier unique
nommé <code>comptes.db</code>. Sur cette installation, il se trouve ici :</p>
<p><code>DOSSIER_DONNEES</code></p>
<p>Une <b>sauvegarde automatique</b> est créée à chaque lancement dans le
sous-dossier <code>sauvegardes\\</code> de ce même dossier (une par jour). Sont
conservées les 10 dernières, plus la première de chacun des 12 derniers mois :
une erreur découverte des semaines plus tard a encore sa copie saine. Si la
copie du jour échoue (disque plein, par exemple), Pécule le dit au
lancement.</p>
<p>En général, vos données sont rangées dans votre dossier personnel
(<code>AppData\\Local\\Pecule</code>), séparément du programme, que vous ayez
pris l'installeur ou l'archive .zip — c'est plus sûr, car une mise à jour du
logiciel ne peut pas les toucher. Exception, l'usage <b>portable</b> : s'il
existe un <code>comptes.db</code> à côté de <code>Pecule.exe</code>, c'est
celui-là qui sert, et tout tient dans un seul dossier, que vous pouvez
déplacer ou emporter sur une clé USB. C'est le cas des installations
commencées avant la version 1.22. Pour rendre la vôtre portable : fermez
Pécule, puis copiez votre <code>comptes.db</code> à côté de
<code>Pecule.exe</code>.</p>
<p><b>Sauvegarde externe.</b> Ces copies automatiques restent sur le même
disque que vos données : si ce disque lâche, elles partent avec lui. Le bouton
<code>Sauvegarde externe</code> (bandeau de gauche, liste « Mes données… ») copie votre
base sur la clé USB ou le disque de votre choix, dans un dossier daté, et
vérifie la copie. Un fichier <code>LISEZMOI.txt</code>, déposé à côté, explique
comment la remettre en service : fermer Pécule, recopier
<code>comptes.db</code> à sa place, relancer. Faites-le de temps en temps, par
exemple après chaque import de relevé : au-delà de 30 jours sans sauvegarde
externe, un bandeau du Bilan vous le rappelle, avec un lien qui la lance.</p>
<p><b>Factures jointes.</b> Les copies de vos factures vivent dans le
sous-dossier <code>pieces\\</code>, à côté de <code>comptes.db</code>. La
<b>sauvegarde externe</b> et l'<b>export vers une autre installation</b> les
emportent avec le reste. La sauvegarde automatique du jour ne copie que la
base, mais une facture retirée (ou dont l'opération est supprimée) n'est pas
effacée tout de suite : sa copie attend environ 13 mois dans
<code>pieces\\retirees\\</code>. Si vous remettez une sauvegarde plus ancienne,
Pécule y retrouve ses factures au lancement suivant.</p>
<p><b>Transférer ou fusionner deux installations.</b> Dans
<code>⚙️ Paramètres</code>, partie « Avancé » : <code>Exporter vers une autre
installation</code> écrit un export complet (un fichier <code>.json</code>,
proposé dans votre dossier Documents),
<code>Fusionner un export</code> le réimporte dans une autre installation de
Pécule. Pour une simple sauvegarde, préférez la sauvegarde externe ci-dessus.</p>
<p>L'export emporte les comptes, opérations, règles, opérations récurrentes et
budgets, les factures jointes, ainsi que les correspondances de libellés, les
catégories masquées et l'encours carte annoncé par le dernier relevé. Avec
beaucoup de factures, le fichier est gros : il contient leurs copies. Les préférences propres à un
poste (apparence, taille du texte, compte affiché) restent sur ce poste.
Les mots ajoutés au dictionnaire du correcteur sont rangés à part, dans
<code>mots-perso.txt</code> à côté de <code>comptes.db</code> : ni les
sauvegardes ni l'export ne l'emportent ; copiez-le vous-même si vous y
tenez.</p>
<div class="warn">⚠️ Réimporter un export <b>fusionne</b> : pour chaque opération,
la version la plus récente gagne. Les correspondances de libellés du fichier
s'ajoutent sans remplacer celles déjà définies ; ses factures jointes
s'ajoutent aussi, sans retirer celles du poste (une facture retirée ici revient
si le fichier l'a encore) ; ses catégories masquées ne
s'appliquent que si ce poste n'en masque aucune ; pour l'encours carte, le
relevé le plus récent l'emporte. Pour revenir exactement à un état antérieur,
préférez la copie du fichier <code>comptes.db</code>. Un fichier abîmé, ou qui
n'est pas un export de Pécule, est refusé sans rien modifier.</div>

<h2>9. Mettre à jour Pécule</h2>
<p><b>Avec l'installeur</b> (<code>Pecule-Setup.exe</code>) : fermez Pécule,
puis lancez le nouvel installeur. Il remplace le programme et ne touche pas à
vos données, rangées à part. S'il trouve Pécule ouvert, il vous demande de le
fermer.</p>
<p>👉 <a href="https://github.com/andre12230-png/Pecule/releases/latest/download/Pecule-Setup.exe"><b>Télécharger
la dernière version de l'installeur</b></a> — lien direct, toujours vers la
version la plus récente :<br>
<code>https://github.com/andre12230-png/Pecule/releases/latest/download/Pecule-Setup.exe</code></p>
<p><b>Y a-t-il une nouvelle version ?</b> Pécule ne se connecte jamais à
Internet et ne peut donc pas vous l'annoncer tout seul. Cliquez sur
<code>Mise à jour</code>, dans la liste <b>Aide…</b> du bandeau de gauche : il
affiche votre version et ouvre la page de la dernière dans votre navigateur.
Si son numéro est plus grand que le vôtre, une mise à jour vous attend. Votre
numéro se lit aussi tout en bas du bandeau de gauche, et dans le titre de la
fenêtre.</p>

<p><b>Avec l'archive .zip</b> : décompressez la nouvelle version où vous
voulez (par-dessus l'ancienne, c'est le plus simple), puis lancez son
<code>Pecule.exe</code>. Vos données, rangées à part dans votre dossier
personnel, sont retrouvées toutes seules. L'installeur et l'archive partagent
ce même dossier : vous pouvez passer de l'un à l'autre sans rien faire. Avec
Scoop, il n'y a rien à faire non plus — <code>scoop update pecule</code>
conserve vos données.</p>

<p><b>En usage portable</b> (un <code>comptes.db</code> à côté de
<code>Pecule.exe</code>, voir la rubrique 8), c'est différent : décompressez
la nouvelle archive <b>par-dessus</b> votre dossier Pécule, en acceptant de
remplacer les fichiers. L'archive ne contient ni <code>comptes.db</code> ni
le dossier <code>sauvegardes</code> : vos opérations ne peuvent pas être
écrasées. <b>Ce qu'il ne faut pas faire</b> : supprimer l'ancien dossier
avant de coller le nouveau, ou mettre le nouveau dossier à la place de
l'ancien. Là, c'est bien votre fichier de données qui disparaît. Dans le
doute, copiez <code>comptes.db</code> ailleurs avant de commencer : c'est un
seul fichier.</p>

<div class="tip">💡 <b>« J'ai mis à jour et l'application est vide. »</b>
Cela n'arrive qu'en usage portable, quand le nouveau Pécule a été lancé
depuis un autre dossier — celui des téléchargements, le plus souvent. Ne
trouvant pas de <code>comptes.db</code> à côté de lui, il a ouvert celui de
votre dossier personnel, vide. <b>Rien n'est perdu</b> : vos données sont
restées dans l'ancien dossier. Pécule le signale au lancement et propose de
reprendre ce fichier ; vous pouvez aussi le faire à tout moment avec
<code>Reprendre un fichier</code>, dans la liste « Mes données… » du bandeau de gauche, tant que
l'installation est vide. Le fichier choisi est <b>copié</b> — l'original
reste où il est.</div>

<p>Une version plus ancienne peut relire une base récente sans l'abîmer : ce
qu'elle ne comprend pas, elle le laisse tranquille, et la version récente le
retrouve en rouvrant le fichier.</p>
"""

GLOSSAIRE_HTML = """

<h1>📚 Glossaire</h1>

<dl>

<dt>Archive</dt>
<dd>Opération ancienne mise de côté par le bouton <code>📦 Archiver</code>.
Elle <b>reste dans vos données</b> : elle sort seulement des listes, des
graphiques, des périodes proposées et des outils. Le solde ne change pas pour
autant, car le total des opérations archivées rejoint le solde de départ, qui
se décale au lendemain de la date de coupure. La case <b>Voir les archives</b>
les réaffiche, et <b>↩ Tout rétablir</b> annule l'archivage.</dd>

<dt>Catégorie</dt>
<dd>Classement principal d'une opération (Alimentation, Transports, Logement…)
utilisé pour les statistiques et le budget. Chaque opération a exactement
une catégorie. Les catégories sont <b>communes à tous vos comptes</b>.</dd>

<dt>Compte</dt>
<dd>Un compte bancaire suivi par l'application : compte courant, livret,
compte joint… Le compte affiché, choisi en haut du bandeau de gauche, commande
tout l'écran. Chaque compte a ses propres <b>opérations, budgets,
prévisionnel et solde de départ</b> ; les <b>règles automatiques, catégories,
sous-catégories et libellés harmonisés</b> sont au contraire communs à tous,
si bien qu'une règle écrite une fois sert partout.</dd>

<dt>Date d'opération</dt>
<dd>Date à laquelle vous avez fait l'achat ou l'opération. C'est la date
« budget » : utile pour savoir <i>quand</i> vous avez dépensé.</dd>

<dt>Date de valeur</dt>
<dd>Date à laquelle la banque débite (ou crédite) effectivement le compte.
Pour une carte à débit immédiat, c'est la même que la date d'opération.
Pour une carte à débit différé, elle peut être plusieurs semaines plus tard.</dd>

<dt>Débit différé</dt>
<dd>Mode de fonctionnement de certaines cartes bancaires où tous les achats
du mois sont regroupés et débités en une seule fois, au début du mois
suivant, à une date fixée par la banque (Pécule la déduit de vos relevés). Reconnu par l'icône ⏱ orange dans la colonne Date valeur.</dd>

<dt>Doublon</dt>
<dd>Opération qui apparaît deux fois dans la base (même date, même montant,
même libellé). L'outil 🔍 Chercher les doublons les détecte et ouvre une liste de
vérification à cocher. Rien n'y est coché d'avance : cochez les vrais doublons
(ou « Tout cocher »), en laissant les achats légitimes (deux achats identiques le
même jour) avant de valider la suppression.</dd>

<dt>Encours</dt>
<dd>Ensemble des opérations en attente de débit, typiquement les achats à
débit différé pas encore prélevés par la banque.</dd>

<dt>Fusionner un export</dt>
<dd>Réimporte un export de Pécule (fichier <code>.json</code> écrit par
« Exporter vers une autre installation ») en le <i>fusionnant</i> avec les
données : pour chaque opération, règle ou récurrence, la version la plus
récente est conservée — une donnée plus récente ici que dans le fichier est
gardée. Les suppressions plus récentes sont reportées. Se trouve dans ⚙️ Paramètres,
partie « Avancé ».</dd>

<dt>Harmonisation</dt>
<dd>Outil qui propose automatiquement des catégorisations basées sur des motifs
prédéfinis (par exemple : tout ce qui contient « Carrefour » → Alimentation).
Distinct des règles : c'est une suggestion ponctuelle, pas une règle persistante.</dd>

<dt>Importer</dt>
<dd>Charger un relevé bancaire (CSV ou OFX) ou un fichier QIF dans l'application. Les
opérations déjà présentes sont reconnues et ignorées, même entre deux relevés
qui se chevauchent ; deux opérations réellement identiques le même jour sont en
revanche toutes deux conservées.</dd>

<dt>OFX</dt>
<dd><i>Open Financial Exchange.</i> Format de relevé que proposent la plupart des
banques à côté du CSV, et parfois à sa place. Il porte les mêmes informations, y
compris un identifiant unique par opération qui rend le réimport parfaitement sûr.
Téléchargez le fichier <code>.ofx</code> depuis le site de votre banque et importez-le
comme un CSV.</dd>

<dt>QIF</dt>
<dd><i>Quicken Interchange Format.</i> Format d'échange commun aux logiciels de
comptes personnels (Microsoft Money, Quicken, GnuCash, HomeBank…). Sert à
reprendre l'historique d'un ancien logiciel : exportez-en un fichier
<code>.qif</code>, un compte à la fois, et importez-le dans Pécule.</dd>

<dt>Libellé</dt>
<dd>Texte descriptif de l'opération tel qu'apparu sur le relevé bancaire
(« CARREFOUR MARKET 5012 », « VIR SEPA SALAIRE », etc.).</dd>

<dt>Motif</dt>
<dd>Texte qu'une règle cherche dans le libellé pour déterminer si elle
s'applique. Sensible à la longueur : <code>CARREFOUR</code> correspond à toutes
les opérations Carrefour ; <code>CARREFOUR MARKET 5012</code> ne correspond
qu'à ce magasin précis.</dd>

<dt>Mouvement du mois (ou de la période)</dt>
<dd>Somme algébrique des opérations sur la période : revenus moins dépenses.
S'il est positif vous avez épargné, s'il est négatif vous avez puisé dans
le solde. Le Bilan et les Opérations le comptent à la date choisie dans le
menu « Date » (date de valeur par défaut) ; le Rapport du mois et le Budget,
toujours à la date d'achat : pour un même mois, les chiffres peuvent donc
différer des achats par carte à débit différé.</dd>

<dt>Opération récurrente</dt>
<dd>Opération qui se répète automatiquement à intervalle fixe (loyer mensuel,
abonnement, salaire…). Définie dans l'écran Prévisionnel.</dd>

<dt>Pointage</dt>
<dd>Action de cocher une opération comme « vérifiée sur le relevé bancaire ».
Symbolisée par ✔ dans la colonne P. Une opération pointée est confirmée par
la banque : sa date et son montant ne devraient plus changer.</dd>

<dt>Période</dt>
<dd>Filtre temporel appliqué aux vues : « Toute la période », une année (« 2025 »),
ou un mois précis (« Mai 2026 »).</dd>

<dt>Prévisionnel</dt>
<dd>Projection des opérations à venir basée sur les opérations récurrentes
déclarées. Permet d'anticiper le solde futur.</dd>

<dt>Rapport du mois</dt>
<dd>Synthèse imprimable d'un mois (soldes, budgets, dépenses par catégorie,
plus grosses dépenses), exportable en PDF. Accessible par le bouton 🖨 Imprimer… du menu
de gauche.</dd>

<dt>Rapprochement bancaire</dt>
<dd>Procédure consistant à comparer ligne à ligne ses opérations enregistrées
avec celles du relevé bancaire. Réalisée via le <i>pointage</i>.</dd>

<dt>Recherche globale</dt>
<dd>Recherche (<code>Ctrl+F</code>) portant sur tout l'historique, toutes
périodes confondues : libellé, note, catégorie, montant ou date.</dd>

<dt>Règle automatique</dt>
<dd>Affectation automatique d'une catégorie et sous-catégorie aux opérations
dont le libellé correspond à un motif donné. Appliquée à chaque import (CSV,
OFX ou QIF) et accessible depuis le bouton Règles auto du bandeau de gauche.</dd>

<dt>Solde bancaire réel (pointé)</dt>
<dd>Montant réellement disponible sur le compte, tel qu'affiché dans la première
tuile du Bilan. Calculé comme : <code>solde initial + opérations pointées</code>
(depuis la date de départ, jusqu'à aujourd'hui). Les opérations non pointées
sont indiquées à part — c'est le solde « engagé ».</dd>

<dt>Solde de départ (solde initial)</dt>
<dd>Valeur de référence du compte à une date donnée, saisie dans Paramètres.
Sert de base pour tous les calculs de solde. <b>Propre à chaque compte.</b>
Si vous archivez des opérations, il se décale à la date de coupure et englobe
tout ce qui a été archivé — le solde affiché reste donc le même.</dd>

<dt>Reste à pointer</dt>
<dd>Somme des opérations pas encore pointées sur la période affichée : ce que
la banque n'a pas encore confirmé. À 0,00 €, la période est entièrement
rapprochée avec le relevé.</dd>

<dt>Sous-catégorie</dt>
<dd>Précision facultative à l'intérieur d'une catégorie
(Alimentation > Restauration rapide, Transports > Carburant…).</dd>

<dt>Taux d'épargne</dt>
<dd>Part des revenus non dépensée : <code>(revenus − dépenses) / revenus ×
100</code>, sans la catégorie <code>Épargne</code> — l'argent mis de côté
n'est pas une dépense. Revenus et dépenses y sont nets : un remboursement se
déduit des dépenses de sa catégorie. Indicateur de santé financière sur la période.</dd>

<dt>Virements internes</dt>
<dd>Catégorie des virements entre vos propres comptes (du compte courant vers
le compte joint, par exemple). Ils restent dans le solde, comme à la banque.
Pour un virement vers un livret, préférez <code>Épargne</code>.</dd>

<dt>Transaction exclue</dt>
<dd>Catégorie spéciale : l'opération ne compte <b>nulle part</b>, pas même
dans le solde (par exemple : ligne récapitulative d'un débit différé, déjà détaillée
achat par achat). Ne l'utilisez pas pour un virement entre vos comptes : le
solde deviendrait faux — prenez <code>Virements internes</code>.</dd>

</dl>
"""


class NoticeView(QWidget):
    """Onglet contenant la notice et le glossaire."""

    def __init__(self, parent=None):
        super().__init__(parent)
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0)

        sub_tabs = QTabWidget()
        sub_tabs.setDocumentMode(True)

        # Notice
        notice = TexteALire()
        notice.setOpenExternalLinks(True)
        notice.setStyleSheet(
            f"QTextBrowser {{ background:{T['carte']}; padding:14px }}")
        # Le dossier des données varie selon le type d'installation : on affiche
        # le vrai chemin plutôt qu'une explication vague, pour que l'utilisateur
        # sache exactement quoi copier lors d'une sauvegarde manuelle.
        notice.setHtml(style_notice()
                       + encadres_visibles(
                           NOTICE_HTML.replace("DOSSIER_DONNEES", _data_dir())))
        sub_tabs.addTab(notice, "📖 Notice d'utilisation")

        # Glossaire
        gloss = TexteALire()
        gloss.setOpenExternalLinks(True)
        gloss.setStyleSheet(
            f"QTextBrowser {{ background:{T['carte']}; padding:14px }}")
        gloss.setHtml(style_glossaire() + GLOSSAIRE_HTML)
        sub_tabs.addTab(gloss, "📚 Glossaire")

        v.addWidget(sub_tabs)

    def refresh(self):
        # Pas de données dynamiques, mais expose la méthode pour cohérence
        pass
