"""Build a DuckDB file from the Job Board snapshot (board/data/snapshot.json).

Grain: one row per job posting in `jobs`; one row per top-5 requirement in `job_requirements`.
Use:   python db/build_duckdb.py board/data/snapshot.json db/job_board.duckdb
The public repo ships DEMO data only. Real data never goes in this repo.
"""
import json, sys, duckdb

src, out = sys.argv[1], sys.argv[2]
snap = json.load(open(src, encoding="utf-8"))
jobs, reqs = [], []
for j in snap["jobs"]:
    a = j.get("align") or {}
    h = j.get("hist") or {}
    fit = str(j.get("fit") or "")
    jobs.append(dict(
        id=j["id"], company=j.get("company"), title=j.get("title"), status=j.get("status"),
        fit_score=int(fit.split()[0]) if fit[:1].isdigit() else None,
        fit_label=fit.split()[1] if len(fit.split()) > 1 else None,
        cv_match=a.get("score"), cv_ceiling=a.get("ceiling"),
        history_tag=h.get("tag"), source=j.get("source"),
        applied=j.get("applied"), closed=j.get("closed"), closed_reason=j.get("closed_reason"),
        updated=j.get("updated"), link=j.get("link")))
    for t in a.get("top5") or []:
        reqs.append(dict(job_id=j["id"], requirement=t.get("req"), in_top_lines=t.get("top"),
                         exact_words=t.get("exact"), has_number=t.get("num")))

con = duckdb.connect(out)
con.execute("DROP TABLE IF EXISTS jobs; DROP TABLE IF EXISTS job_requirements;")
con.execute("""CREATE TABLE jobs (id VARCHAR PRIMARY KEY, company VARCHAR, title VARCHAR, status VARCHAR,
  fit_score INTEGER, fit_label VARCHAR, cv_match DOUBLE, cv_ceiling DOUBLE, history_tag VARCHAR,
  source VARCHAR, applied VARCHAR, closed VARCHAR, closed_reason VARCHAR, updated VARCHAR, link VARCHAR)""")
con.execute("""CREATE TABLE job_requirements (job_id VARCHAR, requirement VARCHAR,
  in_top_lines BOOLEAN, exact_words BOOLEAN, has_number BOOLEAN)""")
cols = ["id","company","title","status","fit_score","fit_label","cv_match","cv_ceiling","history_tag",
        "source","applied","closed","closed_reason","updated","link"]
con.executemany(f"INSERT INTO jobs VALUES ({','.join('?'*len(cols))})", [[r[c] for c in cols] for r in jobs])
con.executemany("INSERT INTO job_requirements VALUES (?,?,?,?,?)",
                [[r["job_id"], r["requirement"], r["in_top_lines"], r["exact_words"], r["has_number"]] for r in reqs])
print("jobs", con.execute("SELECT COUNT(*) FROM jobs").fetchone()[0],
      "requirements", con.execute("SELECT COUNT(*) FROM job_requirements").fetchone()[0])
con.close()
