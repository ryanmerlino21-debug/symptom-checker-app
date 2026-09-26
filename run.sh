#!/bin/bash
# One-command way to start the Symptom Checker app.
# No setup, accounts, or keys needed -- just double-click this file
# (or run: ./run.sh) each time you want to use it.

set -e
cd "$(dirname "$0")"

# Create the virtual environment the first time only.
if [ ! -d ".venv" ]; then
    echo "Setting up for the first time, this may take a minute..."
    python3 -m venv .venv
fi

source .venv/bin/activate
pip install -q -r requirements.txt

echo ""
echo "Starting the app... open this in your browser: http://127.0.0.1:${PORT:-5001}"
echo "(Press Control+C in this window to stop it.)"
echo ""
python3 app.py
