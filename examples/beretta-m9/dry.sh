#!/bin/bash
# headless rehearsal of the live build into a scratch file:  ./dry.sh OUT.blend
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python Scripts/dry.py -- "$(pwd -W)" "$1" 2>&1 | grep "LOG\|Error\|line \|  File\|^  " | cut -c1-230
