#!/bin/sh
# What CTest keeps of the output of a passing test, and what sfw makes of it. Run from the dashboard directory:
#   sh ctest_demo/run_demo.sh
# The same source is built in a short path and in a long one, each time with the limit of CTest and then with
# the limit raised. Needs cmake, a C compiler and uv.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
dashboard=$(dirname "$here")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

count() {   # count LABEL SOURCE_DIR [ctest options]
    label=$1; src=$2; shift 2
    cmake -S "$src" -B "$src/build" >/dev/null && cmake --build "$src/build" >/dev/null
    (cd "$src/build" && ctest --output-junit junit-host.xml "$@" >/dev/null)
    uv run --project "$dashboard" python - "$label" "$src/build/junit-host.xml" <<'PY'
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
from sfw.reports import parse_junit

label, path = sys.argv[1], Path(sys.argv[2])
out = ET.parse(path).getroot().find("testcase").findtext("system-out")
first = out.splitlines()[0]
print(f"{label:<28} line {len(first):>3} chars  system-out {len(out):>5} bytes  cases {len(parse_junit(path)):>2}")
PY
}

mkdir -p "$work/a" "$work/checkouts/runner/work/firmware/firmware/tests/unit"
cp "$here/CMakeLists.txt" "$here/fw_checks.c" "$work/a/"
cp "$here/CMakeLists.txt" "$here/fw_checks.c" "$work/checkouts/runner/work/firmware/firmware/tests/unit/"
long="$work/checkouts/runner/work/firmware/firmware/tests/unit"
count "short path, default limit" "$work/a"
count "long path, default limit" "$long"
count "long path, limit 100000" "$long" --test-output-size-passed 100000
