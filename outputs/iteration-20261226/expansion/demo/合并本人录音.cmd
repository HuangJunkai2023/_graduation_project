@echo off
setlocal
if "%~1"=="" (
  echo Drag your own full-length narration file onto this script.
  pause
  exit /b 1
)
set "PY=%USERPROFILE%\anaconda3\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" -B -X utf8 "%~dp0mix.py" "%~f1"
if not errorlevel 1 start "" explorer.exe "%USERPROFILE%\Videos\OCS_Flash"
pause
