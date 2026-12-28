#!/bin/sh
# usage: tools/run_build.sh <dir of m_*.blend imports> <out dir>
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
"$B" -b --factory-startup --python-exit-code 1 -P "$(dirname "$0")/build_avatars.py" -- "$1" "$2"
