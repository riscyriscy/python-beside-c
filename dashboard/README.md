# sfw: a results dashboard for a C test pipeline

The code of the Phase 3 sections "Reading the reports of a pipeline", "Keeping the runs in SQLite" and "A results
dashboard with Flask and Jinja" of Book 2, "Python Beside C". It reads the reports that a C pipeline leaves in
one directory (JUnit files from CTest, coverage and size numbers, one file for each stage), stores each run in a
SQLite file and shows the runs on a Flask page.

The original is the `tools/sfw` project of the repository of the Embedded Skills Guide, because the publish stage
of `tools/ci.sh` there calls it. This copy is for readers of Book 2. A fix goes into the original first.
The differences are small: the package texts do not name the firmware of that repository, the extra `dashboard`
also installs waitress, and `tests/samples.py` writes six sample report folders so that everything runs without
the firmware.

```
uv sync                                           # the library, pytest and ruff
uv run pytest -q                                  # 21 tests
uv run python -m tests.samples build/history      # six sample runs, run-01 to run-06
uv run sfw summary build/history/run-04           # the results of one folder; exit status 1 when anything failed
for d in build/history/run-*; do uv run sfw ingest $d --db sfw.db; done
uv run sfw runs --db sfw.db
SFW_TOKEN=secret uv run --extra dashboard sfw serve --db sfw.db   # the development server, on 127.0.0.1:5000
SFW_DB=sfw.db SFW_TOKEN=secret uv run --extra dashboard waitress-serve --call sfw.web:create_app
```

`ctest_demo/` is a small C program and a script that show what CTest keeps of its output (Book 2, "Reading the
reports of a pipeline"). It needs cmake and a C compiler.

| Path | What it is |
|---|---|
| `src/sfw/reports.py` | `Run`, `Case` and `Stage`, `parse_junit` (one case for each Unity line) and `load_run` |
| `src/sfw/store.py` | The SQLite schema, `add_run` (one row for a commit and a time), `recent_runs` and `series` |
| `src/sfw/web.py` | `create_app`, the routes, the token check and the trend charts |
| `src/sfw/templates/` | Jinja2 templates of the two pages |
| `src/sfw/cli.py` | `summary`, `ingest`, `runs`, `publish` and `serve` |
| `tests/` | 21 tests, 11 of them for the web part; `samples.py` writes the sample reports |
