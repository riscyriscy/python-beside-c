"""Ctrl+C during a long call into C. Run: sh build.sh && python3 sigint_demo.py"""

import os
import subprocess
import time

import boundary_mod

DATA = bytes(range(256)) * 4096  # 1 MiB
ROUNDS = 2500  # about two seconds of C work on the build machine

for name in ("checksum_blind", "checksum_checked"):
    fn = getattr(boundary_mod, name)
    # SIGINT from another process after 0.2 s, as a terminal sends it for Ctrl+C.
    # A Python thread could not send it: the C loop holds the GIL throughout.
    killer = subprocess.Popen(["sh", "-c", f"sleep 0.2; kill -INT {os.getpid()}"])
    t0 = time.monotonic()
    try:
        fn(DATA, ROUNDS)
        time.sleep(0.1)  # Python code after the call: a pending signal lands here
        print(f"{name}: no interrupt")
    except KeyboardInterrupt:
        print(f"{name}: KeyboardInterrupt after {time.monotonic() - t0:.2f} s")
    killer.wait()
