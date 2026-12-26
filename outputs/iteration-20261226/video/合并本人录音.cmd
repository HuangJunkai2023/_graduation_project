@echo off
setlocal
if "%~1"=="" (
  echo Drag your own full-length narration file onto this script.
  pause
  exit /b 1
)
"%USERPROFILE%\anaconda3\python.exe" -B -X utf8 "%~dp0mix.py" "%~f1"
if not errorlevel 1 start "" explorer.exe "%~dp0..\..\..\project\qa_system\runtime\submission"
pause
