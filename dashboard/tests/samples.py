"""Sample report folders: one run as a pipeline leaves it, and a history of six runs.

The history is generated. Its tests, line coverage, flash size and failures follow the six runs of a real
pipeline on six commits. The branch coverage and the commit hashes are made up. Run it from the dashboard
directory to write the six folders:

    uv run python -m tests.samples build/history
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

JUNIT = """<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="(empty)" tests="2" failures="{failures}">
  <testcase name="test_ringbuf" classname="test_ringbuf" time="0.003" status="{status}">
{failure}    <system-out>./tests/test_ringbuf.c:90:test_new_buffer_is_empty:PASS
./tests/test_ringbuf.c:91:test_mean:{mean}
{extra}-----------------------
{tests} Tests {failures} Failures 0 Ignored
</system-out>
  </testcase>
  <testcase name="test_sampler" classname="test_sampler" time="0.002" status="run"/>
</testsuite>
"""


def write_reports(
    directory: Path,
    failing: bool = False,
    commit: str = "a" * 40,
    flash: int | None = 468,
    gate_failed: bool = False,
    version: str = "v0.1.0-3-gabcdef0",
    subject: str = "A change",
    time: str = "2026-11-02T10:00:00Z",
    extra_tests: int = 0,
    line_percent: float | None = 98.9,
    branch_percent: float | None = 94.1,
    suites: tuple[str, ...] = ("host",),
) -> Path:
    """The files of one run. A suite is a stage with a JUnit file. The numbers stay out when None."""
    directory.mkdir(parents=True, exist_ok=True)
    for suite in suites:
        status = "failed" if failing else "passed"
        (directory / f"stage-{suite}.json").write_text(json.dumps({"name": suite, "status": status, "seconds": 1}))
        extra = "".join(f"./tests/test_ringbuf.c:{92 + i}:test_extra_{i}:PASS\n" for i in range(extra_tests))
        (directory / f"junit-{suite}.xml").write_text(
            JUNIT.format(
                tests=2 + extra_tests,
                failures=1 if failing else 0,
                mean="FAIL:Expected 8 Was 7" if failing else "PASS",
                extra=extra,
                status="fail" if failing else "run",
                failure='    <failure message="Failed"/>\n' if failing else "",
            )
        )
    if line_percent is not None:
        gate = "failed" if gate_failed else "passed"
        (directory / "stage-coverage.json").write_text(json.dumps({"name": "coverage", "status": gate, "seconds": 2}))
        (directory / "coverage.json").write_text(
            json.dumps({"line_percent": line_percent, "branch_percent": branch_percent})
        )
    (directory / "meta.json").write_text(
        json.dumps({"version": version, "commit": commit, "subject": subject, "time": time})
    )
    if flash is not None:
        (directory / "size.json").write_text(
            json.dumps({"flash": flash, "ram": 0, "flash_limit": 262144, "ram_limit": 65536})
        )
    return directory


# version, commit prefix, subject, extra tests, failing, gate failed, line %, branch %, flash
HISTORY = [
    ("v0.1.0-15-ge7993e8", "e7993e8", "Add the first examples", 0, False, False, 98.9, 94.1, 468),
    ("v0.1.0-16-g092cb6f", "092cb6f", "Add stats_max and report it in the demo", 1, False, False, 99.0, 93.9, 576),
    ("v0.1.0-17-g54d69a8", "54d69a8", "Add stats_min and stats_range", 1, False, True, 89.5, 87.8, 712),
    ("v0.1.0-18-g5e7f71f", "5e7f71f", "Round the mean to the nearest value", 1, True, False, None, None, None),
    ("v0.1.0-20-g5650ee6", "5650ee6", "Test stats_min and stats_range", 3, False, False, 99.1, 91.6, 712),
    ("v0.1.0-21-g1a6e20d", "1a6e20d", "Keep the demo small: no max and range", 3, False, False, 99.1, 91.3, 468),
]


def write_history(root: Path) -> list[Path]:
    """Six report folders, run-01 to run-06, one minute apart."""
    folders = []
    for n, (version, short, subject, extra, failing, gate, lines, branches, flash) in enumerate(HISTORY, start=1):
        folders.append(
            write_reports(
                root / f"run-{n:02d}",
                failing=failing,
                gate_failed=gate,
                commit=(short * 6)[:40],
                flash=flash,
                version=version,
                subject=subject,
                time=f"2026-11-02T10:{n:02d}:00Z",
                extra_tests=extra,
                line_percent=lines,
                branch_percent=branches,
                suites=("host", "asan"),
            )
        )
    return folders


if __name__ == "__main__":
    for folder in write_history(Path(sys.argv[1] if len(sys.argv) > 1 else "build/history")):
        print(folder)
