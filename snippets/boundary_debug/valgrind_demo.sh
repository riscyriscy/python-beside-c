#!/bin/sh
# A malloc leak in C, which tracemalloc cannot see, found with valgrind.
# PYTHONMALLOC=malloc makes Python use plain malloc so valgrind can follow it.
set -eu
cd "$(dirname "$0")"
PY=${PY:-python3}
out=$(PYTHONMALLOC=malloc valgrind --leak-check=full --show-leak-kinds=definite \
    "$PY" -c "
import boundary_mod
for _ in range(100):
    boundary_mod.scratch_leaky()
" 2>&1)
echo "$out" | grep -m1 "by 0x.*scratch_leaky" | sed 's/^==[0-9]*== *//; s/0x[0-9A-F]*/0x.../'
echo "$out" | grep "definitely lost:" | sed 's/^==[0-9]*== *//'
