@echo off
setlocal
cd /d "%~dp0"

set "PY=%~dp0.venv\Scripts\python.exe"
set "OUT=%~dp0dist\GameMusicPlayer"

if not exist "%PY%" goto :nopy

echo [1/4] Building with PyInstaller...
"%PY%" -m PyInstaller --noconfirm --clean --console --name GameMusicPlayer main.py
if errorlevel 1 goto :fail

echo [2/4] Copying config files...
copy /y sensors.json "%OUT%" >nul
copy /y rule.json "%OUT%" >nul

echo [3/4] Copying music...
robocopy music "%OUT%\music" /E /NFL /NDL /NJH /NJS /NP >nul

echo [4/4] Copying Tesseract...
if not exist "%ProgramFiles%\Tesseract-OCR\tesseract.exe" goto :notess
robocopy "%ProgramFiles%\Tesseract-OCR" "%OUT%\tesseract" /E /NFL /NDL /NJH /NJS /NP >nul
del /q "%OUT%\tesseract\*.html" 2>nul
del /q "%OUT%\tesseract\*.txt" 2>nul
del /q "%OUT%\tesseract\tessdata\*.jar" 2>nul
del /q "%OUT%\tesseract\tessdata\pdf.ttf" 2>nul
for %%f in ("%OUT%\tesseract\*.exe") do if /i not "%%~nxf"=="tesseract.exe" del /q "%%f"
goto :done

:notess
echo     [WARN] Tesseract-OCR not found, dist will not include tesseract.

:done
echo.
echo Build finished: %OUT%\GameMusicPlayer.exe
pause
exit /b 0

:nopy
echo.
echo [ERROR] venv python not found:
echo         %PY%
echo Please create it first: python -m venv .venv
pause
exit /b 1

:fail
echo.
echo [ERROR] PyInstaller failed, see messages above.
pause
exit /b 1
