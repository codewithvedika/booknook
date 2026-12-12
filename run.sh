#!/usr/bin/env bash
# One-command start (Mac/Linux): creates a virtual env, installs, runs the site.
set -e
cd "$(dirname "$0")/app"
[ -d venv ] || python3 -m venv venv
./venv/bin/pip install -q -r requirements.txt
echo "BookNook running at http://localhost:${PORT:-5000}  (Ctrl+C to stop)"
PORT=${PORT:-5000} ./venv/bin/python app.py
