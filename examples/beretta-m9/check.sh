#!/bin/bash
# ./check.sh FILE.blend OUTDIR shot...   render a saved file and score it (changes nothing in the file)
F="$1"; D="$2"; shift 2; mkdir -p "$D"
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b "$F" --python Scripts/shots.py -- "$(pwd -W)" "$(pwd -W)/$D" "$@" 2>&1 | grep "ERR\|Error\|line "
python Scripts/score.py "$D" > "$D/score.txt"; cat "$D/score.txt"
