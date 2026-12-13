@echo off
rem ==========================================================================
rem  Construit un executable autonome de l'application, puis (au choix) met
rem  a jour votre installation sans jamais toucher a vos donnees.
rem
rem  Resultat : dist\Pecule\ (dossier autonome --onedir)
rem
rem  IMPORTANT : ne recopiez JAMAIS le dossier dist\ entier par-dessus une
rem  installation existante. Si vous avez lance l'application depuis dist\,
rem  une comptes.db VIDE y a ete creee, et elle ecraserait vos operations.
rem  L'etape 4 de ce script fait la mise a jour correctement : elle ne copie
rem  que le programme (Pecule.exe et _internal\).
rem ==========================================================================

setlocal
cd /d "%~dp0"

rem --------------------------------------------------------------------------
rem  Dossier ou l'application est installee : celui qui contient VOTRE
rem  comptes.db. Modifiez cette ligne si vous deplacez l'application.
rem --------------------------------------------------------------------------
set "INSTALL_DIR=F:\budget-app\Pecule"

rem --------------------------------------------------------------------------
rem  Python utilise pour construire : "py", le Python Launcher officiel de
rem  Windows. Ce n est PAS "python" du PATH : sur ce PC ce sont DEUX
rem  installations differentes, avec des bibliotheques differentes. Construire
rem  avec la mauvaise livrerait un programme qui n embarque pas les versions
rem  que les tests ont verifiees.
rem  Pour en imposer un autre, definissez la variable PYTHON avant de lancer
rem  ce script (exemple :  set PYTHON=F:\Python\Python314\python.exe ).
rem --------------------------------------------------------------------------
if not defined PYTHON set "PYTHON=py"
"%PYTHON%" --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo ERREUR : Python est introuvable ^(commande "%PYTHON%"^).
    echo Installez Python, ou definissez la variable PYTHON vers votre python.exe.
    echo.
    pause
    exit /b 1
)
for /f "tokens=*" %%v in ('"%PYTHON%" --version') do set "PYVER=%%v"

rem --------------------------------------------------------------------------
echo.
echo === 1/4 : Verification des outils ===
echo Python : %PYVER%

rem  PySide6 n'est JAMAIS mis a jour automatiquement : une nouvelle version
rem  peut changer le comportement de l'interface. On verifie seulement qu'il
rem  est present. Pour le mettre a jour, faites-le volontairement a la main.
"%PYTHON%" -c "import PySide6" >nul 2>&1
if errorlevel 1 (
    echo PySide6 est absent : installation...
    "%PYTHON%" -m pip install --quiet PySide6
    if errorlevel 1 (
        echo ERREUR : impossible d'installer PySide6.
        pause
        exit /b 1
    )
)
"%PYTHON%" -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo PyInstaller est absent : installation...
    "%PYTHON%" -m pip install --quiet pyinstaller
    if errorlevel 1 (
        echo ERREUR : impossible d'installer PyInstaller.
        pause
        exit /b 1
    )
)
rem  Correcteur d'orthographe de la case Note (facultatif dans Pecule, mais
rem  livre dans l'exe) : sans lui, l'exe marche sans rien souligner.
"%PYTHON%" -c "import spellchecker" >nul 2>&1
if errorlevel 1 (
    echo pyspellchecker est absent : installation...
    "%PYTHON%" -m pip install --quiet pyspellchecker
    if errorlevel 1 (
        echo ERREUR : impossible d'installer pyspellchecker.
        pause
        exit /b 1
    )
)
rem  Versions affichees par un appel direct : dans un for /f, cmd coupe la
rem  commande sur les guillemets internes ("python" -c "import ...").
"%PYTHON%" -c "import PySide6, PyInstaller; print('PySide6     :', PySide6.__version__); print('PyInstaller :', PyInstaller.__version__)"

rem --------------------------------------------------------------------------
echo.
echo === 2/4 : Construction de l'executable ===
rem  Informations d'identite du .exe (nom, version, copyright). Sans elles,
rem  Windows affiche << Editeur inconnu >> et un panneau vide dans
rem  l'avertissement SmartScreen. Regenerees a chaque fois depuis APP_VERSION.
"%PYTHON%" "%~dp0outils\version_exe.py" "%~dp0build\version-exe.txt"
if errorlevel 1 (
    echo ERREUR : impossible de generer les informations de version.
    pause
    exit /b 1
)
"%PYTHON%" -m PyInstaller ^
    --noconfirm ^
    --onedir ^
    --windowed ^
    --name "Pecule" ^
    --icon "%~dp0Budget.ico" ^
    --version-file "%~dp0build\version-exe.txt" ^
    --add-data "%~dp0Budget.ico;." ^
    --add-data "%~dp0auteur.png;." ^
    --add-data "%~dp0icones;icones" ^
    --collect-data spellchecker ^
    --distpath "%~dp0dist" ^
    --workpath "%~dp0build" ^
    --specpath "%~dp0build" ^
    pecule.py
if errorlevel 1 (
    echo ERREUR : la construction a echoue.
    pause
    exit /b 1
)
if not exist "%~dp0dist\Pecule\Pecule.exe" (
    echo ERREUR : l'executable n'a pas ete produit.
    pause
    exit /b 1
)

rem --------------------------------------------------------------------------
echo.
echo === 3/4 : Nettoyage du dossier de construction ===
rem  Si l'executable a ete lance depuis dist\, il y a cree une base. On ne
rem  l'efface plus : rien ne prouve qu'elle est vide (soldes, budgets,
rem  regles comptent aussi). On s'arrete et on demande de la deplacer
rem  (audit du 14/10/2026, A07).
if exist "%~dp0dist\Pecule\comptes.db" (
    echo.
    echo ARRET : un fichier de comptes se trouve dans le dossier de construction :
    echo    %~dp0dist\Pecule\comptes.db
    echo Il ne doit pas partir avec le programme et peut contenir des donnees.
    echo Deplacez-le ailleurs, ou mettez-le a la Corbeille s'il ne sert a rien,
    echo puis relancez Construire-Exe.bat. Rien n'a ete supprime.
    pause
    exit /b 1
) else (
    echo Rien a nettoyer.
)

rem --------------------------------------------------------------------------
echo.
echo === 4/4 : Mise a jour de votre installation ===
if not exist "%INSTALL_DIR%\Pecule.exe" (
    echo Aucune installation trouvee dans :
    echo    %INSTALL_DIR%
    echo Etape ignoree. Pour une PREMIERE installation, copiez le dossier
    echo    %~dp0dist\Pecule\
    echo la ou vous voulez : il est autonome.
    goto :fin
)

echo Installation detectee : %INSTALL_DIR%
if exist "%INSTALL_DIR%\comptes.db" (
    for %%f in ("%INSTALL_DIR%\comptes.db") do echo Vos donnees : comptes.db ^(%%~zf octets^) - NE SERA PAS TOUCHEE.
)
echo Seront remplaces : Pecule.exe et le dossier _internal\
echo.

rem  L'application doit etre fermee, sinon la copie echoue a moitie.
tasklist /fi "imagename eq Pecule.exe" 2>nul | find /i "Pecule.exe" >nul
if not errorlevel 1 (
    echo ERREUR : l'application est en cours d'execution.
    echo Fermez-la, puis relancez ce script.
    pause
    exit /b 1
)

choice /c ON /n /m "Mettre a jour cette installation ? [O = oui, N = non] "
if errorlevel 2 (
    echo Mise a jour annulee. L'executable reste disponible dans dist\.
    goto :fin
)

echo.
echo Copie du programme...
copy /y "%~dp0dist\Pecule\Pecule.exe" "%INSTALL_DIR%\Pecule.exe" >nul
if errorlevel 1 (
    echo ERREUR : copie de l'executable impossible.
    pause
    exit /b 1
)
rem  /MIR ne s'applique qu'au sous-dossier _internal (uniquement du
rem  programme) : ni comptes.db ni sauvegardes\ ne sont concernes.
robocopy "%~dp0dist\Pecule\_internal" "%INSTALL_DIR%\_internal" /MIR /NFL /NDL /NJH /NJS /NP >nul
if errorlevel 8 (
    echo ERREUR : copie des bibliotheques impossible.
    pause
    exit /b 1
)
echo Mise a jour terminee.
if exist "%INSTALL_DIR%\comptes.db" (
    for %%f in ("%INSTALL_DIR%\comptes.db") do echo Verification : comptes.db toujours la ^(%%~zf octets^).
)

:fin
echo.
echo ==========================================================================
echo  Termine.
echo    Executable construit : %~dp0dist\Pecule\Pecule.exe
if exist "%INSTALL_DIR%\Pecule.exe" echo    Installation         : %INSTALL_DIR%\Pecule.exe
echo ==========================================================================
echo.
pause
