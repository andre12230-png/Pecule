"""Point d'entrée de l'application."""
import os
import sqlite3
import sys
import traceback
from datetime import datetime

from PySide6.QtCore import (
    QCoreApplication, QEvent, QLibraryInfo, QLocale, QLockFile, QRectF, Qt,
    QTranslator, QUrl,
)
from PySide6.QtGui import QColor, QDesktopServices, QIcon, QPalette, QPen
from PySide6.QtWidgets import (
    QApplication, QMessageBox, QProxyStyle, QStyle, QStyleFactory, QToolTip,
)

from .erreurs import erreur_en_clair
from .utils import (_app_dir, _data_dir, backup_db, BaseAbimee,
                    BaseInaccessible,
                    SauvegardeImpossible)
from .database import Database
from .labels import charger_alias
from . import premier_theme
from .constants import APP_VERSION, DB_PATH, fichier_livre
from .theme import (CLAIR, SOMBRE, T, TAILLE_NORMALE, TAILLES, choisir_theme,
                    enregistrer_taille, est_sombre, lire_taille, lire_theme)
from .ui.habillage import reperage_suspendu
from .ui.main_window import MainWindow
from .ui.menus import garder_les_menus_a_l_ecran

def installer_traduction_qt(app) -> bool:
    """Passe en français les boutons et messages fournis par Qt lui-même.

    Les boutons « OK / Cancel » des boîtes de dialogue, les « Yes / No » des
    questions, les intitulés des fenêtres de choix de fichier ne viennent pas
    de notre code : Qt les fabrique. Sans cette traduction, une application
    entièrement française affiche « Cancel » sous le nez de l'utilisateur.

    Qt livre ses propres traductions (`qtbase_fr.qm`). On les charge plutôt que
    de renommer les boutons un par un : cela couvre d'un coup tous les
    dialogues, y compris ceux qu'on n'écrit pas nous-mêmes.

    Le traducteur doit rester référencé aussi longtemps que l'application, d'où
    son rangement sur l'objet `app` : un traducteur ramassé par le garbage
    collector cesse silencieusement de traduire.

    Retourne True si la traduction a été chargée. En cas d'échec (fichier
    absent d'une installation), l'application démarre quand même — en anglais
    pour ces quelques mots, ce qui vaut mieux que de ne pas démarrer.
    """
    chemins = [QLibraryInfo.path(QLibraryInfo.TranslationsPath)]
    # Second recours : le dossier livré avec PySide6. PyInstaller le recopie
    # tel quel dans `_internal/PySide6/translations/` — vérifié dans l'exe —,
    # si bien que ce chemin vaut aussi bien en développement qu'une fois gelé.
    try:
        import PySide6
        chemins.append(os.path.join(os.path.dirname(PySide6.__file__),
                                    "translations"))
    except Exception:
        pass
    chemins.append(os.path.join(_app_dir(), "translations"))
    for dossier in chemins:
        if not dossier or not os.path.isdir(dossier):
            continue
        tr = QTranslator(app)
        if tr.load("qtbase_fr", dossier):
            app.installTranslator(tr)
            app._traducteur_qt = tr          # garde une référence vivante
            return True
    return False


# ──────────────── Erreurs imprévues : le clic ne reste pas muet ─────────────
# Sans ce filet, une erreur qu'aucun écran n'attendait s'écrit dans une
# console qui n'existe pas : le bouton semble ne rien faire, l'utilisateur
# croit l'action faite (audit du 30/10/2026). Le détail va dans un fichier
# du dossier des données, qui ne quitte jamais le PC.
JOURNAL_ERREURS = "pecule-erreurs.log"
TAILLE_MAX_JOURNAL = 1_000_000      # octets ; au-delà, il repart de zéro


def consigner_erreur(dossier: str, type_, valeur, trace):
    """Ajoute l'erreur au journal et rend son chemin, ou None si le fichier
    ne peut pas s'écrire : le filet ne doit pas devenir une panne de plus."""
    chemin = os.path.join(dossier, JOURNAL_ERREURS)
    try:
        trop_gros = (os.path.exists(chemin)
                     and os.path.getsize(chemin) > TAILLE_MAX_JOURNAL)
        with open(chemin, "w" if trop_gros else "a", encoding="utf-8") as f:
            f.write(f"\n=== {datetime.now():%d/%m/%Y %H:%M:%S} — "
                    f"Pécule {APP_VERSION} ===\n")
            f.write("".join(traceback.format_exception(type_, valeur, trace)))
    except OSError:
        return None
    return chemin


def filet_erreurs(type_, valeur, trace) -> None:
    """Note une erreur imprévue et la dit (voir sys.excepthook dans main)."""
    if issubclass(type_, KeyboardInterrupt):
        sys.__excepthook__(type_, valeur, trace)
        return
    chemin = consigner_erreur(_data_dir(), type_, valeur, trace)
    if QApplication.instance() is None:
        sys.__excepthook__(type_, valeur, trace)
        return
    message = ("Une erreur inattendue s'est produite : la dernière action n'a "
               "peut-être pas abouti. Vérifiez-la avant de continuer.\n\n"
               "Vos données déjà enregistrées restent en place.")
    if chemin:
        message += f"\n\nLe détail est noté dans :\n{chemin}"
    QMessageBox.critical(None, "Erreur inattendue", message)


def appliquer_taille(nom: str) -> None:
    """Pose le zoom de la taille choisie, à appeler AVANT de créer
    QApplication (voir theme.py). Un zoom déjà réglé sur la machine garde la
    priorité."""
    facteur = TAILLES[nom][1]
    if facteur != 1.0:
        os.environ.setdefault("QT_SCALE_FACTOR", str(facteur))


def _verifier_taille_ecran(fenetre, nom: str) -> None:
    """La taille choisie ne tient plus dans l'écran (PC relié à un écran
    plus petit) : les boutons seraient hors d'atteinte. Le prochain démarrage
    repart en taille normale, et on le dit."""
    if nom == TAILLE_NORMALE:
        return
    if (fenetre.minimumSizeHint().width()
            <= fenetre.screen().availableGeometry().width()):
        return
    enregistrer_taille(TAILLE_NORMALE)
    QMessageBox.warning(
        fenetre, "Taille du texte trop grande",
        f"La taille « {TAILLES[nom][0]} » est trop grande pour cet écran. "
        "Fermez Pécule et rouvrez-le : il repartira en taille normale.")


class DossierDonneesInutilisable(OSError):
    """Le verrou n'a pas pu être posé parce que le dossier des données est
    introuvable ou protégé en écriture — et non parce qu'une autre fenêtre
    le tient."""


def verrouiller_instance(dossier: str):
    """Réserve la base pour cette fenêtre. Retourne le verrou, ou None si une
    autre fenêtre l'a déjà. Lève DossierDonneesInutilisable si le dossier ne
    permet pas de poser le verrou : on annonçait alors « déjà ouvert », et
    l'on renvoyait vers une fenêtre qui n'existait pas (audit du 23/09/2026).

    Deux fenêtres ouvertes sur le même fichier se marchent dessus sans rien
    dire : chacune garde en mémoire ce qu'elle a lu, la dernière écriture
    gagne, et un import — une longue transaction — peut échouer sur
    « database is locked ». Rien n'empêchait de lancer l'application deux
    fois, ce qui arrive vite en double-cliquant sur son icône.

    Qt fait le reste du travail : le fichier de verrou porte le numéro du
    processus, et si celui-ci n'existe plus (plantage, coupure de courant),
    le verrou est repris automatiquement au lancement suivant."""
    verrou = QLockFile(os.path.join(dossier, "pecule.lock"))
    # Sur cette machine, c'est le numéro de processus qui tranche : un verrou
    # tenu par une fenêtre ouverte n'est jamais volé, quel que soit son âge
    # (vérifié par un test). Le délai ci-dessous ne sert qu'au cas où Qt ne
    # PEUT pas savoir — un fichier de verrou venu d'un autre ordinateur,
    # recopié avec le dossier lors d'une mise à jour ou depuis une clé USB.
    # Sans lui, un tel fichier interdirait le démarrage pour toujours.
    verrou.setStaleLockTime(30_000)      # 30 s
    if not verrou.tryLock(200):
        if verrou.error() == QLockFile.LockFailedError:
            return None                  # une autre fenêtre le tient
        raise DossierDonneesInutilisable(dossier)
    return verrou


# ──────────────── Thème clair ou sombre, jamais celui de Windows ───────────
# Pécule s'affiche dans le thème choisi dans ⚙️ Paramètres (clair par
# défaut), quel que soit le réglage de Windows : c'est un choix, pas un oubli.
# Attention au piège corrigé le 16/09/2026 : la palette était construite à
# partir de celle du système (`app.palette()`), et l'on n'y remplaçait que les
# FONDS. Sur un poste réglé en « mode sombre », Qt fournit une palette dont les
# TEXTES sont blancs : ceux-ci se retrouvaient sur le fond crème imposé ici,
# donc invisibles — la boîte « Bienvenue dans Pécule » apparaissait vide.
# La palette est désormais construite entièrement, textes compris, sans rien
# emprunter au système. Ses couleurs viennent de comptesbudget/theme.py.

# Gardé pour les tests qui le vérifient sur le crème.
_GRIS_PALE = CLAIR["texte_discret"]

# Reliefs que Fusion dessine avec Light, Mid, Dark… (cadres, onglets,
# séparateurs). Laissés à leur valeur par défaut — claire —, ils
# formaient des traits blancs sur le fond sombre. Le clair garde les
# valeurs de Qt, inchangées depuis toujours.
# Gris neutres de l'allure moderne (16-12-2026) : les bruns d'avant
# (#45443E…) se voyaient dans les cadres et les menus.
_RELIEFS_SOMBRES = {
    QPalette.Light: "#4A505A",
    QPalette.Midlight: "#3A3F48",
    QPalette.Mid: "#2A2E35",
    QPalette.Dark: "#0E1013",
    QPalette.Shadow: "#08090B",
}


def palette_pour(t: dict) -> QPalette:
    """La palette Qt d'un thème, construite de zéro — fonds ET textes.

    Ne prend rien à la palette du système : c'est ce qui garantit la même
    apparence sur un poste réglé en clair et sur un poste réglé en sombre.

    Fonds de l'allure moderne (contrôle du 16-12-2026) : tout ce qui n'a pas
    de style à lui (menus, liste de suggestion, boutons ordinaires, cadres)
    gardait le crème et le brun de l'ancienne allure. Page au gris pâle,
    cases, listes et boutons au fond des cartes, une ligne sur deux au fond
    de page, comme les tableaux des cartes."""
    pal = QPalette()
    for role, cle in (
            (QPalette.Window, "moderne_fond"), (QPalette.WindowText, "texte"),
            (QPalette.Base, "moderne_carte"), (QPalette.Text, "texte"),
            (QPalette.AlternateBase, "moderne_fond"),
            (QPalette.Button, "moderne_carte"), (QPalette.ButtonText, "texte"),
            (QPalette.ToolTipBase, "bulle_fond"),
            (QPalette.ToolTipText, "bulle_texte"),
            (QPalette.Highlight, "selection"),
            (QPalette.HighlightedText, "texte_selection"),
            (QPalette.PlaceholderText, "texte_discret"),
            (QPalette.BrightText, "texte_selection"),
            (QPalette.Link, "lien"), (QPalette.LinkVisited, "lien_vu")):
        pal.setColor(role, QColor(t[cle]))
    # Ce qui est désactivé s'efface, sans disparaître pour autant.
    for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText):
        pal.setColor(QPalette.Disabled, role, QColor(t["texte_desactive"]))
    if t is SOMBRE:
        for role, couleur in _RELIEFS_SOMBRES.items():
            pal.setColor(role, QColor(couleur))
    return pal


def palette_claire() -> QPalette:
    """La palette du thème clair, celui de référence."""
    return palette_pour(CLAIR)


def palette_sombre() -> QPalette:
    """La palette du thème sombre (charte commune du 12/10/2026)."""
    return palette_pour(SOMBRE)


class StyleClair(QProxyStyle):
    """Le style « Fusion », plus un contour lisible aux cases à cocher et aux
    boutons radio.

    Avec la palette claire, Fusion ne leur donnait qu'un contour pâle : une
    case décochée disparaissait dans les listes des assistants. La charte
    veut 3 pour 1 pour ce qu'on clique : contour T["contour"] (relecture
    du 30/09/2026), éclairci en thème sombre."""

    def __init__(self):
        super().__init__(QStyleFactory.create("Fusion"))

    @staticmethod
    def contour() -> QColor:
        """Le contour du thème de la session, lu au moment de dessiner."""
        return QColor(T["contour"])

    def drawPrimitive(self, element, option, painter, widget=None):
        super().drawPrimitive(element, option, painter, widget)
        if element in (QStyle.PE_IndicatorCheckBox,
                       QStyle.PE_IndicatorItemViewItemCheck,
                       QStyle.PE_IndicatorRadioButton):
            painter.save()
            painter.setRenderHint(painter.RenderHint.Antialiasing,
                                  element == QStyle.PE_IndicatorRadioButton)
            # Trait d'un pixel d'écran, posé au milieu de la case : en taille
            # Grande ou Très grande, un trait sur le bord tombait à cheval sur
            # deux pixels et Qt le coupait, le bord gauche disparaissait
            # (signalé le 01/11/2026, tests/test_contour_des_cases.py).
            stylo = QPen(self.contour(), 1)
            stylo.setCosmetic(True)
            painter.setPen(stylo)
            painter.setBrush(Qt.NoBrush)
            cadre = QRectF(option.rect).adjusted(0.5, 0.5, -0.5, -0.5)
            if element == QStyle.PE_IndicatorRadioButton:
                painter.drawEllipse(cadre)
            else:
                painter.drawRect(cadre)
            painter.restore()
        elif element == QStyle.PE_FrameLineEdit:
            # Case de saisie (n'est appelé que si elle a un cadre).
            self._contour_de_champ(option, painter)

    def drawComplexControl(self, control, option, painter, widget=None):
        super().drawComplexControl(control, option, painter, widget)
        # Listes déroulantes, cases de date et de montant.
        if (control in (QStyle.CC_ComboBox, QStyle.CC_SpinBox)
                and getattr(option, "frame", True)):
            self._contour_de_champ(option, painter)

    def _contour_de_champ(self, option, painter) -> None:
        """Contour visible autour d'une case de saisie ou d'une liste, en
        thème sombre seulement.

        Fusion leur dessine un bord presque noir : sur la page sombre, on ne
        voyait plus où cliquer (barre des filtres des Opérations, signalé le
        07-11-2026, tests/test_contour_des_champs.py). Le clair garde son
        dessin d'origine. Une case qui a le clavier garde le cadre bleu de
        Fusion, qui montre où l'on tape."""
        if not est_sombre() or option.state & QStyle.State_HasFocus:
            return
        painter.save()
        # Sans lissage, comme pour les cases à cocher : en taille Grande ou
        # Très grande, un trait lissé s'étalait sur deux pixels pâles.
        painter.setRenderHint(painter.RenderHint.Antialiasing, False)
        # Même trait d'un pixel d'écran que pour les cases à cocher.
        stylo = QPen(self.contour(), 1)
        stylo.setCosmetic(True)
        painter.setPen(stylo)
        painter.setBrush(Qt.NoBrush)
        cadre = QRectF(option.rect).adjusted(0.5, 0.5, -0.5, -0.5)
        painter.drawRoundedRect(cadre, 2, 2)
        painter.restore()


def _poser_palette(app: QApplication, palette: QPalette) -> None:
    """Style Fusion et palette complète, infobulles comprises.

    Le style « Fusion » est indispensable : les styles natifs de Windows
    peignent certains textes eux-mêmes, sans consulter la palette. Il est
    posé à travers StyleClair, qui ajoute un contour lisible aux cases."""
    app.setStyle(StyleClair())
    app.setPalette(palette)
    # Les infobulles ont leur palette à elles, prise au système, que
    # setPalette() ne touche pas : chez l'auteur, fond #3C3C3C et texte
    # #D4D4D4 au lieu du jaune pâle et du noir de la charte (01/10/2026,
    # tests/test_infobulles.py).
    QToolTip.setPalette(palette)


def appliquer_theme(app: QApplication) -> None:
    """Impose à l'application le thème de la session (voir theme.py)."""
    _poser_palette(app, palette_pour(T))
    # Essai de design moderne (12-12-2026) : habillage commun des fenêtres
    # secondaires, aux couleurs du thème qui vient d'être posé.
    from .ui.habillage import appliquer_habillage
    appliquer_habillage(app)


def appliquer_theme_clair(app: QApplication) -> None:
    """Impose à l'application son apparence claire, celle de référence."""
    _poser_palette(app, palette_claire())


def message_base_abimee(dossier: str) -> str:
    """Ce que dit Pécule quand sa base ne se lit pas (audit du 08/10/2026 :
    l'appli s'arrêtait sur un message technique en anglais)."""
    sauvegardes = os.path.join(dossier, "sauvegardes")
    # Un journal oublié serait appliqué à la sauvegarde remise en place, et
    # l'abîmerait à son tour (audit du 27/12/2026, E2).
    journal = ("\n\nIMPORTANT : déplacez aussi ailleurs le fichier "
               "« comptes.db-journal » de ce dossier, sinon il abîmerait la "
               "sauvegarde remise en place."
               if os.path.exists(os.path.join(dossier, "comptes.db-journal"))
               else "")
    return (
        "Le fichier de vos comptes (comptes.db) est abîmé : Pécule ne peut "
        "pas l'ouvrir. Rien n'a été modifié.\n\n"
        "Vos sauvegardes automatiques, une par jour, sont dans :\n"
        f"{sauvegardes}\n\n"
        "Pour revenir à la plus récente : fermez ce message, copiez le "
        "dernier fichier « comptes-AAAA-MM-JJ.db » dans le dossier\n"
        f"{dossier},\n"
        "puis renommez-le « comptes.db » (gardez l'ancien sous un autre nom, "
        f"au cas où) et relancez Pécule.{journal}")


def _prevenir_base_abimee() -> None:
    """Le message, avec un bouton qui ouvre le dossier des sauvegardes."""
    dossier = _data_dir()
    boite = QMessageBox(QMessageBox.Critical, "Comptes illisibles",
                        message_base_abimee(dossier))
    ouvrir = boite.addButton("Ouvrir le dossier des sauvegardes",
                             QMessageBox.ActionRole)
    boite.addButton("Fermer", QMessageBox.RejectRole)
    boite.exec()
    if boite.clickedButton() is ouvrir:
        QDesktopServices.openUrl(QUrl.fromLocalFile(
            os.path.join(dossier, "sauvegardes")))


def message_base_inaccessible(raison: str) -> str:
    """Ce que dit Pécule quand sa base ne s'ouvre pas pour une autre raison
    qu'un fichier défectueux (audit du 27/12/2026, E2)."""
    return (
        f"Pécule n'arrive pas à ouvrir vos comptes pour l'instant.\n\n{raison}"
        "\n\nNe remplacez aucun fichier : rien n'indique que vos comptes "
        "soient en cause. Fermez les programmes qui peuvent les utiliser "
        "(sauvegarde, synchronisation), ou redémarrez l'ordinateur, puis "
        "relancez Pécule.")


def _prevenir_base_inaccessible(raison: str) -> None:
    QMessageBox.warning(None, "Comptes indisponibles",
                        message_base_inaccessible(raison))


def _ouvrir_base():
    """La base, ou None après avoir prévenu si elle ne s'ouvre pas."""
    try:
        return Database()
    except sqlite3.OperationalError as e:
        # Occupée, disque en erreur… : pas une base abîmée.
        _prevenir_base_inaccessible(erreur_en_clair(e))
        return None
    except sqlite3.DatabaseError:
        _prevenir_base_abimee()
        return None


def imposer_format_francais():
    """Montants et dates « à la française » (1 850,00 ; lundi, janvier),
    quelle que soit la langue du système. Essai sous Linux du 29/10/2026 : un
    système réglé en anglais, ou en langue « C » (cas de WSL), faisait écrire
    « 1,850.00 » dans les cases de montant. Sous un Windows français, rien ne
    change."""
    QLocale.setDefault(QLocale(QLocale.French, QLocale.France))


def fermer_proprement(fenetre) -> None:
    """Détruit la fenêtre principale, et avec elle ses fenêtres secondaires,
    tant que Python fonctionne encore normalement.

    Sans cela, elles étaient laissées au ménage de fin de PySide6, et Python
    s'arrêtait parfois brutalement après la fermeture de la fenêtre (« Fatal
    Python error: Aborted », 17-12-2026) : une fenêtre secondaire ouverte par
    exec() passe sous la propriété de Python tout en gardant la fenêtre
    principale pour parent, et ce ménage détruisait parfois la fenêtre
    principale deux fois. Environ 1 fermeture sur 20 après avoir ouvert des
    fenêtres secondaires ; aucune sur 300 essais avec cette fonction.
    La sauvegarde du jour, faite au démarrage, n'était pas en cause.

    deleteLater puis sendPostedEvents(DeferredDelete) : la destruction a lieu
    tout de suite, sans faire tourner d'autre événement (même geste que la
    fixture detruire_les_fenetres de conftest.py)."""
    fenetre.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


def main():
    # Le thème se lit avant tout le reste : la première boîte de message
    # (verrou, sauvegarde) doit déjà avoir les bonnes couleurs.
    choisir_theme(lire_theme())
    imposer_format_francais()
    taille = lire_taille()
    appliquer_taille(taille)
    app = QApplication(sys.argv)
    sys.excepthook = filet_erreurs
    appliquer_theme(app)
    installer_traduction_qt(app)
    # Sans quoi un menu ouvert près du bas passait sous la barre des tâches.
    garder_les_menus_a_l_ecran(app)

    # Icône d'application (visible dans la barre des tâches Windows)
    ico_path = fichier_livre("Budget.ico")
    if ico_path:
        app.setWindowIcon(QIcon(ico_path))
        # Sous Windows : associer l'AppUserModelID pour que l'icône
        # de la barre des tâches soit celle de l'app, pas de Python
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "andre.Pecule.1.0")
        except Exception:
            pass

    # Une seule fenêtre à la fois sur une même base (cf. verrouiller_instance).
    try:
        verrou = verrouiller_instance(_data_dir())
    except DossierDonneesInutilisable:
        QMessageBox.critical(
            None, "Pécule ne peut pas démarrer",
            "Pécule ne peut pas écrire dans le dossier de ses données :\n"
            f"{_data_dir()}\n\n"
            "Vérifiez que ce dossier existe et n'est pas en lecture seule "
            "(clé USB protégée, par exemple). Si la Sécurité Windows protège "
            "vos dossiers contre les rançongiciels (« Accès contrôlé aux "
            "dossiers »), autorisez-y Pecule.exe.")
        return
    if verrou is None:
        QMessageBox.warning(
            None, "Pécule est déjà ouvert",
            "Une fenêtre de Pécule utilise déjà vos données.\n\n"
            "Deux fenêtres ouvertes en même temps se contrediraient : "
            "l'une écraserait les saisies de l'autre. Retrouvez la fenêtre "
            "déjà ouverte dans la barre des tâches.")
        return
    app._verrou_instance = verrou    # à garder vivant tant que l'appli tourne

    # Tout premier lancement : demander Clair ou Sombre (16/10/2026, voir
    # premier_theme.py). Après le verrou (pas de question si Pécule est déjà
    # ouvert), avant la sauvegarde du jour et la fenêtre.
    nom = premier_theme.demander_au_premier_lancement(None, DB_PATH)
    if nom:
        choisir_theme(nom)
        appliquer_theme(app)

    # Sauvegarde quotidienne AVANT d'ouvrir la base. Un échec ne bloque pas
    # l'ouverture, mais il se dit : il passait inaperçu, et l'on croyait
    # avoir une copie de la veille (audit du 23/09/2026).
    try:
        bak = backup_db()
    except BaseAbimee:
        _prevenir_base_abimee()
        return
    except BaseInaccessible as e:
        _prevenir_base_inaccessible(erreur_en_clair(e))
        return
    except SauvegardeImpossible as e:
        bak = None
        QMessageBox.warning(
            None, "Sauvegarde du jour impossible",
            "La copie de sécurité du jour n'a pas pu être faite :\n"
            f"{erreur_en_clair(e)}\n\n"
            "Pécule s'ouvre quand même, mais vos données ne sont pas "
            "sauvegardées aujourd'hui. Vérifiez la place libre sur le disque, "
            "ou faites une « Sauvegarde externe » (bandeau de gauche, « Mes données… »).")

    db = _ouvrir_base()
    if db is None:
        return
    # Correspondances de libellés propres à cette base (« raison sociale du
    # relevé » → « enseigne »), utilisées par tout le nettoyage de libellés.
    charger_alias(db.get_alias_libelles())
    with reperage_suspendu(app):
        w = MainWindow(db, ecrans_a_la_demande=True)
    _verifier_taille_ecran(w, taille)
    if bak:
        w.statusBar().showMessage(
            f"Base : {db.path}   —   💾 Sauvegarde du jour : {bak}")
    with reperage_suspendu(app):
        w.show()
    code = app.exec()
    # La fenêtre est fermée : on la détruit nous-mêmes avant de quitter
    # (voir fermer_proprement).
    fermer_proprement(w)
    sys.exit(code)


if __name__ == "__main__":
    main()
