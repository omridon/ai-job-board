#!/usr/bin/env bash
# Builds the demo database twice. The second run must keep a note that a person typed.
set -euo pipefail
cd "$(dirname "$0")"
T=$(mktemp -d)
cp demo_sources/*.csv "$T/"
cp ../board/data/snapshot.json "$T/board_snapshot.json"
python3 pipeline/run.py "$T" "$T/test.duckdb"
python3 -c "import duckdb,sys; duckdb.connect(sys.argv[1]).execute(\"UPDATE edits.companies SET my_tier='A' WHERE company='Company B'\")" "$T/test.duckdb"
python3 pipeline/run.py "$T" "$T/test.duckdb" > /dev/null
python3 - "$T/test.duckdb" ../board/data/snapshot.json <<'PY'
import duckdb, json, sys
c = duckdb.connect(sys.argv[1], read_only=True)
q = lambda s: c.execute(s).fetchone()[0]
assert q("SELECT COUNT(*) FROM jobs") == len(json.load(open(sys.argv[2], encoding="utf-8"))["jobs"])
assert q("SELECT my_tier FROM companies WHERE company = 'Company B'") == "A", "a refresh lost a typed note"
assert q("SELECT COUNT(*) FROM jobs j LEFT JOIN companies k USING (company_id) WHERE k.company_id IS NULL") == 0
print("ok:", q("SELECT COUNT(*) FROM jobs"), "jobs,", q("SELECT COUNT(*) FROM companies"), "companies,", q("SELECT COUNT(*) FROM people"), "people")
PY
