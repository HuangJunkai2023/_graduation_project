@echo off
setlocal
cd /d "%~dp0"
"..\..\project\qa_system\.venv-win\Scripts\python.exe" -B -m streamlit run source\manual_review.py --server.address 127.0.0.1 --server.port 8516 --browser.gatherUsageStats false
if errorlevel 1 pause
