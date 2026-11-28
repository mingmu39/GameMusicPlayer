@echo off
cd /d %~dp0
call .venv\Scripts\activate.bat
python -m PyInstaller --noconfirm --clean --console --name GameMusicPlayer main.py
copy /y sensors.json dist\GameMusicPlayer\ >nul
copy /y rule.json    dist\GameMusicPlayer\ >nul
if not exist dist\GameMusicPlayer\music (
    robocopy music dist\GameMusicPlayer\music /E >nul
)
echo 打包完成：dist\GameMusicPlayer\GameMusicPlayer.exe
pause