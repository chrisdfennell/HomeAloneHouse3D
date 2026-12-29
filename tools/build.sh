#!/bin/sh
# Everything from the models to the pictures.   sh tools/build.sh <rooms to bake|none> <size> <samples> <test|shots> <views>
cd "$(dirname "$0")/.." || exit 1
mkdir -p shots
# One round at a time: a second one waits, or they overwrite each other's files.
until mkdir shots/.round 2>/dev/null; do sleep 2; done
trap 'rmdir shots/.round' EXIT
[ -n "$SKIP_HOUSE" ] || pwsh -NoProfile tools/blender.ps1 build_house || exit 1
pwsh -NoProfile -Command "& tools/blender.ps1 bake -More '$1','${2:-2048}','${3:-64}'" && pwsh -NoProfile tools/run.ps1 ${4:-shots} -Only "$5"
echo ROUND DONE
