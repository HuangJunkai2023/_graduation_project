@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "..\..\project\qa_system\start_windows.ps1" -Review
if errorlevel 1 pause
