#!/bin/sh
# The scripted evening, with only what went wrong at the end.   sh tools/test.sh
cd "$(dirname "$0")/.." || exit 1
mkdir -p shots
until mkdir shots/.round 2>/dev/null; do sleep 2; done
trap 'rmdir shots/.round' EXIT
pwsh -NoProfile tools/run.ps1 test > shots/test.log 2>&1
echo ROUND DONE >> shots/test.log
