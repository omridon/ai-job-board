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
print("All checks passed. Score:", R["score"])
