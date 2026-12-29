#!/bin/sh
# One round of work on a view: models, light, pictures.   sh tools/round.sh "bookcase_real television_real" living 2048 64 corner,corner_tv
cd "$(dirname "$0")/.." || exit 1
[ "$1" = all ] && pwsh -NoProfile tools/blender.ps1 build_house
[ -n "$1" ] && pwsh -NoProfile tools/blender.ps1 build_props $([ "$1" = all ] || echo "$1")
[ -n "$2" ] && pwsh -NoProfile -Command "& tools/blender.ps1 bake -More '$2','$3','$4'"
pwsh -NoProfile tools/run.ps1 shots -Only "$5" $6
echo ROUND DONE
