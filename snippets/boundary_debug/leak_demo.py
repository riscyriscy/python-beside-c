"""Finding a reference leak in an extension. Run: sh build.sh && python3 leak_demo.py"""

import sys
import tracemalloc
from collections.abc import Callable

import boundary_mod

CALLS = 100_000


def grown(fn: Callable[[int], tuple[int, int]]) -> int:
    """Bytes of Python memory still held after CALLS calls."""
    tracemalloc.start()
    before = tracemalloc.get_traced_memory()[0]
    for i in range(CALLS):
        fn(1000 + i)
    after = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    return after - before


print(f"pair_fixed: {grown(boundary_mod.pair_fixed):,} bytes still held")
print(f"pair_leaky: {grown(boundary_mod.pair_leaky):,} bytes still held")

token = object()
print("refcount of token before:", sys.getrefcount(token))
for _ in range(5):
    boundary_mod.remember(token)
print("refcount of token after five calls:", sys.getrefcount(token))
