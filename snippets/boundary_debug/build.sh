#!/bin/sh
# Builds boundary_mod for the python3 on PATH (or $PY). Run: sh build.sh
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
inc=$("$PY" -c "import sysconfig; print(sysconfig.get_paths()['include'])")
ext=$("$PY" -c "import sysconfig; print(sysconfig.get_config_var('EXT_SUFFIX'))")
gcc -O2 -g -Wall -Wextra -Wno-unused-parameter -shared -fPIC -I"$inc" \
    boundary_mod.c -o "boundary_mod$ext"
