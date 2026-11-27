#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 -m unittest discover -s tests -p 'test_*.py' -v
TZ=America/New_York node --test tests/model.test.js
node --check web/ui.js
python3 scripts/build.py
