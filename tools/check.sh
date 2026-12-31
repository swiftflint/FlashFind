#!/bin/sh
# Builds the launcher and runs every test. Stops at the first broken stage.
set -e
cd "$(dirname "$0")/.."
B="${BLOOD:-$HOME/.blood/toolchains/v0.0.28/bin/blood.exe}"
"$B" build flashfind.main -o build/FlashFind.exe
"$B" test &
unit=$!
python tests/e2e.py
wait $unit
