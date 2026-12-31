#!/bin/sh
# go.sh NAME "steps" ["extra app arguments"]: one scripted run against build/data/NAME.
cd "$(dirname "$0")/.." && powershell -NoProfile -ExecutionPolicy Bypass -File tools/drive.ps1 -Exe "$PWD/build/FlashFind.exe" -Out build/shots -Data "$1" -Steps "$2" -More "$3" 2>&1
