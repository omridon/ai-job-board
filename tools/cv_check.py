#!/usr/bin/env python3
"""cv_check.py - is this tailored CV true, specific and human? Same input, same answer.

Checks (no AI, no network):
  1. SOURCE   every bullet comes from a line in the base CV or the confirmed facts file.
  2. NUMBERS  every number is in those sources.
  3. TOOLS    every tool name is in those sources.
  4. GENERIC  no stock phrases that anyone could write.
  5. PROOF    every job bullet has a number or a named thing.
  6. COPY     no run of 7 or more words copied from the ad.
  7. STYLE    no semicolons, long dashes or cut words, plus your own rules.

Use:
  python3 cv_check.py --page onepager.txt --sources base_cv.txt facts.txt --ad ad.txt [--rules my_rules.json]
my_rules.json: {"never": ["words that must not appear"], "own_line_ok": ["lines you wrote yourself and approved"]}
Exit code 0 = pass. 1 = something to fix.
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import match_words as M

GENERIC = ["results-driven", "result-oriented", "results-oriented", "team player", "highly motivated", "self-motivated", "passionate", "proven track record",
 "track record of success", "dynamic professional", "detail-oriented professional", "go-getter", "think outside the box", "thinks outside the box", "synergy", "leverage", "leveraging",
 "leveraged", "spearheaded", "cutting-edge", "state-of-the-art", "best-in-class", "world-class", "seamless", "seamlessly", "robust", "holistic", "utilize", "utilized",
 "fast learner", "hard-working", "strong communicator", "excellent communication skills", "wide range of", "various stakeholders", "drive business value", "driving business value",
 "unlock", "unlocking", "elevate", "empower", "transformative", "game-changing", "ever-evolving", "fast-paced world", "data-driven professional", "seasoned", "adept at",
 "proficient in chatgpt", "uses ai daily", "committed to excellence", "value-add", "thought leader", "deep understanding of", "track record"]
STOP = set("a an the and or of in on to for with by from at as is are was were be been that which who whose its it this these i my our their into across both all more most than then over under per using used use via".split())


def words(t): return [w for w in re.findall(r"[a-z0-9\u0590-\u05ff+#%$]+", t.lower())]
def stem(w): return re.sub(r"(ing|ed|ies|es|s|ion|ions)$", "", w) if len(w) > 5 else w
def key(t): return {stem(w) for w in words(t) if w not in STOP and len(w) > 1}
def nums(t): return {re.sub(r"[,\s]", "", n).rstrip(".") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", t)}


def page_lines(t):
    """Lines of a finished page: join until a bullet mark, a full stop, a heading or an empty line."""
    out, cur = [], ""
    def end():
        nonlocal cur
        if cur: out.append(cur)
        cur = ""
    for raw in re.sub(r"[\u200b\u200e\u200f\u202a-\u202e\u2066-\u2069]", "", t).replace("\f", "\n").splitlines():
        l = raw.strip()
        if re.fullmatch(r"[●•▪▸*\-–]?", l): end(); continue
        if re.match(r"[●•▪▸]\s", l): end(); l = l[1:].strip()
        head = l.isupper() or re.search(r"\b(19|20)\d\d\s*-\s*(\d{4}|present)", l, re.I) or re.match(r"[A-Z.]{4,} \(", l) or (len(l) < 90 and l.count(" | ") >= 2)
        if head: end(); out.append(l); continue
        cur = cur + l if cur.endswith("-") else (cur + " " + l).strip()
        if re.search(r"[.]$", l): end()
    end(); return out


def bullets(page):
    """Job bullets and opening lines. Contact lines and skills lists are left out."""
    out = []
    for raw in page_lines(page):
        if re.search(r"@|linkedin|github\.com|^\+?\d[\d\s-]{7,}$", raw, re.I) or raw.count(" | ") >= 2: continue
        if len(raw.split()) >= 8: out.append(raw)
    return out


def check(page, sources, ad, F, rules):
    src = [l for s in sources for l in page_lines(s) if len(l.split()) > 3]
    # Two neighbour lines may be merged into one bullet, so pairs count as a source too.
    pool = [(l, key(l)) for l in src] + [(a + " | " + b, key(a) | key(b)) for a, b in zip(src, src[1:])]
    alltext = "\n".join(sources); ok_own = {o.strip().lower() for o in rules.get("own_line_ok", [])}
    P, V, rows, allk = [], [], [], key(alltext)
    sn = nums(alltext)
    for b in bullets(page):
        k = key(b); best = max(pool, key=lambda x: (len(k & x[1]) / max(1, len(k)), -len(x[0])))
        share = round(100 * len(k & best[1]) / max(1, len(k)))
        own = b.strip().lower() in ok_own
        rows.append({"line": b, "from": best[0], "share": share, "own": own})
        lost = sorted(k - allk); rows[-1]["new_words"] = lost
        if share < 60 and not own and len(lost) > .25 * len(k): P.append(("SOURCE", b, "no source line says this. Words not in any source: " + ", ".join(lost[:8])))
        elif share < 60 and not own: V.append((b, "built from several source lines. Read it out loud and check it is true"))
        if not own and len(b.split()) >= 8 and not re.search(r"\d", b):
            h = M.hits(F, b); named = [w for f in h for w in h[f]["same"] if re.match(r"[A-Z]", w)] or re.findall(r"(?<!^)(?<![.|●] )\b[A-Z][A-Za-z]{2,}", b)
            if not named: P.append(("PROOF", b, "no number and no named thing"))
    for n in sorted(nums(page) - sn):
        l = next((x for x in page.splitlines() if n in re.sub(r",", "", x)), "")
        if not re.search(r"@|\d{7,}|linkedin|github|https?:", l, re.I): P.append(("NUMBERS", n, "not in the sources: " + l.strip()[:100]))
    for f, d in F.items():
        near = [(w, [p]) for w, p in d["_n"] if re.match(r"[A-Z][A-Za-z]*[a-z][A-Za-z]*$|[A-Z]+$|dbt$", w) and len(w) > 2]
        for w, P2 in d["_p"] + (near if f not in ("ownership", "ai") and not d.get("domain") else []):
            m = next((m for p in P2 for m in [p.search(page)] if m), None)
            if m and not any(p.search(alltext) for p in P2): P.append(("TOOLS", w, "not in the sources"))
    low = " " + " ".join(re.findall(r"[a-z\-']+", page.lower())) + " "
    for g in GENERIC:
        if f" {g} " in low: P.append(("GENERIC", g, "anyone could write this. Say what you did"))
    for g in rules.get("never", []):
        if re.search(r"(?<!\w)" + re.escape(g) + r"(?!\w)", page, re.I): P.append(("STYLE", g, "your own rule"))
    for pat, why in [(";", "semicolon"), ("\u2014|\u2013", "long dash"), (r"\b(Adv|Mgmt|Dev|Exp|Sr|Dept)\.", "cut word")]:
        m = re.search(pat, page)
        if m: P.append(("STYLE", page[max(0, m.start() - 25):m.end() + 15].replace("\n", " "), why))
    if ad:
        A, n = " ".join(words(ad)), 7; w = words(page); i = 0; srcw = " ".join(words(alltext))
        while i + n <= len(w):
            j = i + n
            if " ".join(w[i:j]) in A and " ".join(w[i:j]) not in srcw:
                while j < len(w) and " ".join(w[i:j + 1]) in A: j += 1
                P.append(("COPY", " ".join(w[i:j]), f"{j - i} words in a row from the ad")); i = j
            else: i += 1
    return P, V, rows


def main():
    a = argparse.ArgumentParser(); a.add_argument("--page", required=True); a.add_argument("--sources", required=True, nargs="+"); a.add_argument("--ad"); a.add_argument("--rules")
    a.add_argument("--trace", action="store_true", help="show the source line of every bullet"); x = a.parse_args()
    F = M.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "word_families.json"))
    rd = lambda p: open(p, encoding="utf8").read()
    P, V, rows = check(rd(x.page), [rd(s) for s in x.sources], rd(x.ad) if x.ad else "", F, json.load(open(x.rules, encoding="utf8")) if x.rules else {})
    if x.trace:
        for r in rows: print(f"{r['share']:3}%  {r['line'][:120]}\n      from: {r['from'][:150]}")
        print()
    for k, w, why in P: print(f"FIX {k}: {w[:140]} -> {why}")
    for w, why in V: print(f"READ: {w[:140]} -> {why}")
    print(f"{'PASS' if not P else 'FIX FIRST'}: {len(rows)} lines checked, {len(P)} to fix, {len(V)} to read out loud."); sys.exit(1 if P else 0)


if __name__ == "__main__": main()
