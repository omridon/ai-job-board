"""Run: python3 tools/test_tools.py  (no packages needed)"""
import json, os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)); E = os.path.join(D, "examples")
def run(*a, seed="0"): return subprocess.run([sys.executable, *a], capture_output=True, text=True, cwd=D, env={**os.environ, "PYTHONHASHSEED": seed})
ex = lambda n: os.path.join(E, n)
args = ["match_words.py", "--ad", ex("ad.txt"), "--cv", ex("base_cv.txt"), "--musts", ex("musts.json"), "--json"]
a = run(*args); R = json.loads(a.stdout); F = R["families"]
assert all(run(*args, seed=str(s)).stdout == a.stdout for s in range(1, 6)), "same input must give the same answer"
assert F["sql"]["bucket"] == "SAME WORD"
assert F["ab_testing"]["bucket"] == "SAME MEANING", "split testing = A/B testing"
assert F["bi_tool"]["bucket"] == "OTHER TOOL" and F["bi_tool"]["products_missing"] == ["Tableau"], "Looker is not Tableau"
assert F["statistics"]["bucket"] == "MISSING", "a gap stays a gap"
assert R["blind"] == ["You love bouldering."], R["blind"]
assert R["score"]["total"] == int(sum(R["score"]["parts"].values()) + .5)
g = run("cv_check.py", "--page", ex("good_page.txt"), "--sources", ex("base_cv.txt"), "--ad", ex("ad.txt")); assert g.returncode == 0, g.stdout
b = run("cv_check.py", "--page", ex("bad_page.txt"), "--sources", ex("base_cv.txt"), "--ad", ex("ad.txt")); assert b.returncode == 1
for k in ("SOURCE", "NUMBERS: 11", "TOOLS: Snowflake", "TOOLS: Kafka", "GENERIC", "COPY"): assert "FIX " + k in b.stdout, (k, b.stdout)
W = json.load(open(os.path.join(D, "word_families.json"), encoding="utf8")); same = {}
for k, f in W.items():
    if k[0] == "_": continue
    for w in f["same"]: assert w.lower() not in same, (w, k, same[w.lower()]); same[w.lower()] = k
assert open(os.path.join(D, "word_families.json"), "rb").read() == open(os.path.join(D, "..", "board", "data", "word_families.json"), "rb").read(), "the two copies of the word list differ"
sys.path.insert(0, D); import match_words as M  # short "must" lines are needs, not headings, in English and in Hebrew
M.load(os.path.join(D, "word_families.json"))
for ad in ("ניתוח מסדי נתונים גדולים ומורכבים\nניסיון ב- SQL – חובה\nניסיון ב-Tableau ו-Python - יתרון", "Work with product teams on data\nSQL - must\nTableau - advantage"):
    assert len(M.ask_lines(ad)) == 3, M.ask_lines(ad)
import directory_feed as F  # The Directory feed, no network: right match, no company-code match, changed ad, gone ad, layoffs, new lead
role = lambda i, c, t, u, o=5, k="low": {"id": i, "company": {"name": c}, "title": t, "url": u, "openDays": o, "ghostRisk": k, "location": "Tel Aviv"}
RO = [role("comeet:11.AAA", "Company A", "DevOps Engineer", "https://www.comeet.com/jobs/companya/F2.004/devops/11.AAA"),
     role("comeet:37.573", "Company A", "BI Team Leader", "https://www.comeet.com/jobs/companya/F2.004/bi/37.573", 120, "high"),
     role("greenhouse:8990028002", "Company B", "Senior Product Analyst", "https://job-boards.greenhouse.io/b/jobs/8990028002"),
     role("ashby:x", "Company C", "Data Analyst", "https://x.example/1"), role("ashby:y", "Company C", "Junior Data Analyst", "https://x.example/2"),
     role("ashby:z", "Company E", "Product Economics Analyst", "https://x.example/3")]
row = lambda i, c, t, s, **k: {"id": i, "company": c, "title": t, "status": s, **k}
B = {"meta": {}, "jobs": [row("1", "Company A", "BI Team Leader (Comeet 37.573)", "ready", link="https://www.comeet.com/jobs/companya/F2.004/bi/37.573"),
     row("2", "Company B", "Product Analytics Manager", "ready", link="https://job-boards.greenhouse.io/b/jobs/8990028002", dir={"id": "greenhouse:8990028002", "t": "Product Analytics Manager"}),
     row("3", "Company D", "Data Lead", "ready", dir={"id": "z", "t": "Data Lead"}), row("4", "Company A", "Data Analyst", "closed"),
     row("5", "Company E Gaming", "Product Economics (Tel Aviv)", "parked")]}
r = F.feed(B, RO, [], [{"type": "layoffs", "company": {"name": "Company B"}, "publishedDate": "2026-10-01", "title": "x", "url": "u"},
     {"type": "layoffs", "company": {"name": "Company A"}, "publishedDate": "2024-10-01", "title": "old", "url": "u"}], "2026-12-24")
J = B["jobs"]
assert (J[0]["dir"]["t"], J[0]["dir"]["open"]) == ("BI Team Leader", 120), "the company code in a Comeet link is not a job number"
assert J[1]["dir"]["was"] == "Product Analytics Manager" and len(r["changed"]) == 1
assert J[2]["dir"]["gone"] == "2026-12-24" and J[2]["status"] == "ready", "gone is a sign, never a status change"
assert "dir" not in J[3] and list(B["meta"]["dir"]["co"]) == ["Company B"], B["meta"]
assert [x["title"] for x in r["leads"]] == ["Data Analyst"], r["leads"]
asked = []
def fake(slug): asked.append(slug); return {"a": {"kind": "office", "city": "Tel Aviv", "geo": {"lat": 32.0641234, "lng": 34.78}}, "b": {"kind": "registered", "geo": {"lat": 1, "lng": 1}}}.get(slug)
F.offices(B, {"Company A": "a", "Company B": "b"}, "2026-12-24", fake); F.offices(B, {"Company A": "a"}, "2026-12-25", fake); CO = B["meta"]["dir"]["co"]
assert CO["Company A"]["geo"]["lat"] == 32.0641 and "geo" not in CO["Company B"] and asked == ["a", "b"], "a real office only, and ask once in 30 days"
print("All checks passed. Score:", R["score"])
