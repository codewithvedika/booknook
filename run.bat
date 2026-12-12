@echo off
REM One-command start (Windows): double-click this file.
cd /d "%~dp0app"
if not exist venv python -m venv venv
venv\Scripts\pip install -q -r requirements.txt
echo BookNook running at http://localhost:5000  (close this window to stop)
start http://localhost:5000
venv\Scripts\python app.py
