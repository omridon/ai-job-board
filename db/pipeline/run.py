"""Job search database: one command, three curated tables (jobs, companies, people).

    python db/pipeline/run.py <sources folder> <database file>

Steps: 1 raw (each source as it arrived, all text)  2 clean  3 final tables  4 checks.
What you type in the `edits` tables is never overwritten by a new run.
Only board_snapshot.json is required. Any other missing file loads as an empty table.
A failed check that would hurt the data stops the run and keeps the old database.
"""
import csv, datetime, hashlib, json, os, shutil, sys, tempfile
import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {  # raw table: (file, columns)
    "company_names": ("company_names.csv", ["raw_name", "company", "kind", "note"]),
    "target_companies": ("target_companies.csv", ["company", "lists", "feed", "open_roles_israel", "analyst_roles", "careers_url"]),
    "startup_directory": ("startup_directory.csv", ["slug", "name", "website", "city", "sector", "founded", "stage", "one_liner", "total_raised_usd",
                          "last_round_type", "last_round_amount_usd", "last_round_date", "employees_min", "employees_max", "hiring_open", "last_verified", "profile_url"]),
    "contacts": ("contacts.csv", ["name", "company", "role", "person_type", "note", "source"]),
    "linkedin_connections": ("linkedin_connections.csv", ["First Name", "Last Name", "URL", "Company", "Position", "Connected On"]),
}

KEEP = ("edits.companies", "edits.people", "ops.load_log", "main.job_status_history")


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest() if os.path.exists(path) else None


def read_csv(path, cols):
    """Read the wanted columns only. Emails and phones in a file are not loaded."""
    if not os.path.exists(path):
        return []
    lines = open(path, encoding="utf-8-sig", newline="").read().splitlines(True)
    # LinkedIn puts a few note lines above the header: start at the first line that has the first wanted column
    start = next((i for i, l in enumerate(lines) if cols[0] in l and cols[-1] in l), None)
    if start is None:
        raise SystemExit(f"STOP: {os.path.basename(path)} has no header with {cols[0]!r} and {cols[-1]!r}")
    return [[(r.get(c) or "").strip() or None for c in cols] for r in csv.DictReader(lines[start:])]


def table(con, name, cols, rows, load_id):
    con.execute(f'CREATE OR REPLACE TABLE raw.{name} (load_id VARCHAR, ' + ", ".join(f'"{c}" VARCHAR' for c in cols) + ")")
    if rows:
        con.executemany(f"INSERT INTO raw.{name} VALUES ({','.join('?' * (len(cols) + 1))})", [[load_id, *r] for r in rows])


def load_raw(con, src, load_id, now):
    log = []
    p = os.path.join(src, "board_snapshot.json")
    if not os.path.exists(p):
        raise SystemExit("STOP: board_snapshot.json is missing")
    snap, meta = json.load(open(p, encoding="utf-8")), None
    meta = snap.get("meta", {})
    J = lambda o: json.dumps(o, ensure_ascii=False)
    parts = {
        "board_jobs": (["id", "body"], [[j["id"], J(j)] for j in snap["jobs"]]),
        "board_recruiters": (["name", "company", "role", "profile", "status", "last", "next"],
                             [[r.get(k) or None for k in ("name", "company", "role", "profile", "status", "last", "next")] for r in snap.get("recruiters") or []]),
        "remote_companies": (["company", "body"], [[r.get("company"), J(r)] for r in (snap.get("remote") or {}).get("companies", [])]),
        "know_someone": (["company", "people", "checked"], [[k, str(v.get("n", 0)), v.get("at")] for k, v in ((meta.get("know") or {}).get("companies") or {}).items()]),
        "past_employers": (["name", "match_key"], [[e["name"], m] for e in meta.get("past_employers") or [] for m in e["match"]]),
    }
    for t, (cols, rows) in parts.items():
        table(con, t, cols, rows, load_id)
        log.append((t, "board_snapshot.json", sha(p), len(rows)))
    p = os.path.join(src, "board_clicks.jsonl")
    rows = []
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            try:
                o = json.loads(line)
            except ValueError:
                continue
            if isinstance(o, dict) and "id" in o and "data" in o:
                rows.append([o["id"], J(o["data"])])
    table(con, "board_clicks", ["id", "body"], rows, load_id)
    log.append(("board_clicks", "board_clicks.jsonl", sha(p), len(rows)))
    for t, (f, cols) in FILES.items():
        p = os.path.join(src, f)
        if t == "linkedin_connections" and os.path.exists(os.path.join(src, "Connections.csv")):
            f, p = "Connections.csv", os.path.join(src, "Connections.csv")   # the name LinkedIn gives the file
        rows = read_csv(p, cols)
        table(con, t, cols, rows, load_id)
        log.append((t, f, sha(p), len(rows)))
    con.executemany("INSERT INTO ops.load_log VALUES (?,?,?,?,?,?)", [[load_id, now, t, f, h, n] for t, f, h, n in log])
    return log


def run_sql(con, name):
    con.execute(open(os.path.join(HERE, "sql", name), encoding="utf-8").read())


def main(src, out, now=None):
    now = now or datetime.datetime.now().replace(microsecond=0)
    load_id = now.strftime("%Y%m%d_%H%M%S")
    work = os.path.join(tempfile.mkdtemp(), "build.duckdb")   # build elsewhere, copy at the end: a failed run leaves your file as it was
    # the oldest file format: DBeaver and older DuckDB versions can open it
    con = duckdb.connect(work, config={"storage_compatibility_version": "v1.0.0"})
    run_sql(con, "00_setup.sql")
    if os.path.exists(out):      # carry over what a refresh must never lose: your notes and the history
        con.execute(f"ATTACH '{out}' AS old (READ_ONLY)")
        have = {f"{r[0]}.{r[1]}" for r in con.execute("SELECT table_schema, table_name FROM information_schema.tables WHERE table_catalog = 'old'").fetchall()}
        for t in KEEP:
            if t in have:
                con.execute(f"INSERT INTO {t} BY NAME SELECT * FROM old.{t}")
        con.execute("DETACH old")
    log = load_raw(con, src, load_id, now)
    con.execute("SET VARIABLE load_id = ?", [load_id])
    con.execute("SET VARIABLE loaded_at = ?::TIMESTAMP", [now])
    for f in ("01_clean.sql", "02_final.sql", "03_checks.sql"):
        run_sql(con, f)
    checks = con.execute("SELECT check_name, level, bad_rows, meaning FROM ops.checks ORDER BY level, check_name").fetchall()
    print("load", load_id)
    for t, f, _, n in log:
        print(f"  raw.{t:22} {n:6} rows  {f}")
    for t in ("jobs", "companies", "people"):
        print(f"  {t:26} {con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:6} rows")
    stop = [c for c in checks if c[1] == "stop" and c[2]]
    for name, level, bad, meaning in checks:
        print(f"  check {'FAIL' if bad and level == 'stop' else 'look' if bad else 'ok  '} {name}: {bad}  ({meaning})")
    con.execute("CHECKPOINT")
    con.close()
    if stop:
        raise SystemExit("STOP: the old database was kept")
    shutil.copyfile(work, out)
    shutil.rmtree(os.path.dirname(work), ignore_errors=True)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
