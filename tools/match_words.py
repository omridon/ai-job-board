#!/usr/bin/env python3
"""match_words.py - compare a job ad with a CV, the same way every time.

What it does (no AI, no network, no randomness):
  1. Splits the ad into lines.
  2. Finds word families in each line (word_families.json).
  3. Checks the CV for each family: SAME WORD, SAME MEANING, OTHER TOOL, NEAR, or MISSING.
     A product name is never swapped for another one: Looker is not Tableau.
  4. Lists every ad line it could not read, and every new tool name. Nothing is skipped in silence.
  5. With --musts, computes the CV match score. The formula is fixed.

Use:
  python3 match_words.py --ad ad.txt --cv cv.txt
  python3 match_words.py --ad ad.txt --cv cv.txt --musts musts.json --json

musts.json (a person or an AI writes it, with a quote from the ad for each line):
  {"title_true": true, "musts": [{"quote": "...", "proven": 1}, {"quote": "...", "proven": 0.5}],
   "top5": ["sql", "dashboards", "kpi", "ab_testing", "insights"]}
  proven: 1 = a job bullet proves it. 0.5 = only the skills list shows it. 0 = not on the CV.
"""
import argparse, json, os, re, sys

HEB = re.compile(r"[\u0590-\u05FF]")
SECTION_ON = re.compile(r"(requirement|qualification|what you.ll|what you will|responsibilit|you will|you have|must have|nice to have|advantage|preferred|required|main duties|the role|your experience|what we.re looking|skills|דרישות|תיאור|תחומי אחריות|יתרון|חובה)", re.I)
SECTION_OFF = re.compile(r"^(about (us|the company|[A-Z])|equal opportunity|benefits|why join|perks|we offer|our values)", re.I)
COMMON = set("""the a an and or of in with for to on at by as is are be you your we our this that from who will can must have has including based strong proven
experience ability knowledge background excellent high level job role team work working data analyst analysis analytics business company israel tel aviv advantage plus preferred
required requirements qualifications responsibilities description about translate define build design create develop collaborate drive support partner lead own manage
monday sunday hybrid full time e.g i.e eg computer science engineering mathematics economics master hebrew""".split())


NO_NUMBER = ("degree", "english", "hebrew")

def rx(phrase):
    """One phrase -> a tolerant pattern: spaces, hyphens and simple endings may differ."""
    heb = bool(HEB.search(phrase))
    toks = [t for t in re.split(r"[\s\-/]+", phrase) if t]
    parts = []
    for i, t in enumerate(toks):
        e = re.escape(t)
        if not heb and re.fullmatch(r"[A-Za-z]{4,}", t):
            low = t.lower()
            if low.endswith("y"): e = re.escape(t[:-1]) + r"(?:y|ies|ied|ying)"
            elif low.endswith("e"): e = re.escape(t[:-1]) + r"(?:e|es|ed|ing)"
            else: e += r"(?:s|es|ed|ing)?"
        elif not heb and re.fullmatch(r"[A-Z]{2,4}", t): e += r"s?"
        parts.append(e)
    body = r"[\s\-/]*".join(parts) if "/" in phrase else r"[\s\-]+".join(parts)
    if heb: return re.compile(r"(?<![\u0590-\u05FF])(?:[והבלמשכ]{0,2})" + body + r"(?![\u0590-\u05FF])")
    flags = 0 if re.fullmatch(r"[A-Z]{2,3}|Adjust|Segment|Clarity|Priority|Spark|Cursor|Claude|Looker|Office", phrase) else re.I
    return re.compile(r"(?<![A-Za-z0-9])" + body + r"(?![A-Za-z0-9])", flags)


def load(path):
    F = {k: v for k, v in json.load(open(path, encoding="utf8")).items() if not k.startswith("_")}
    for f in F.values():
        f["_s"] = [(p, rx(p)) for p in f["same"]]
        f["_n"] = [(p, rx(p)) for p in f["near"]]
        f["_p"] = [(g[0], [rx(w) for w in g]) for g in f.get("names", [])]  # products
    FAM.clear(); FAM.update(F)
    return F


def lines_of(text):
    """Join wrapped lines, drop bullets."""
    out, prev = [], 0
    text = re.sub(r"[\u200e\u200f\u202a-\u202e\u2066-\u2069]", "", text)
    for raw in text.replace("\f", "\n").splitlines():
        s = raw.strip()
        if not s: prev = 0; continue
        new = bool(re.match(r"^[●•▪▸*\-–]\s", s))
        s = re.sub(r"^[●•▪▸*\-–]\s*", "", s)
        if prev > 76 and not new and out and not re.search(r"[.:;]$", out[-1]): out[-1] += " " + s
        elif prev > 76 and not new and out and s[:1].islower(): out[-1] += " " + s
        else: out.append(s)
        prev = len(raw.rstrip())
    return out


def ask_lines(ad):
    """Only the lines that ask for something: duties and requirements."""
    on, out = False, []
    for l in lines_of(ad):
        if SECTION_OFF.match(l) and (len(l) < 60 or re.match(r"About [A-Z]", l)): on = False; continue
        if l.endswith(":") and len(l) < 90 and not hits_any(l): on = on or bool(SECTION_ON.search(l)); continue
        if len(l) < 60 and SECTION_ON.search(l) and not re.search(r"[.]$", l):
            # a short line such as "SQL - must" is a need, not a heading
            if not (hits_any(l) or re.search(r"[-–]\s*(חובה|יתרון|must|advantage|a plus|required|preferred)", l, re.I)): on = True; continue
        if on and len(l.split()) >= 2: out.append(l)
    return out or [l for l in lines_of(ad) if len(l.split()) >= 3]


def hits_any(l):
    return any(p.search(l) for f in FAM.values() for _, p in f["_s"]) if FAM else False


FAM = {}


def hits(F, line):
    r = {}
    for k, f in F.items():
        s = [m.group(0) for _, p in f["_s"] for m in [p.search(line)] if m]
        n = [m.group(0) for _, p in f["_n"] for m in [p.search(line)] if m]
        if s or n: r[k] = {"same": s, "near": n}
    return r


def norm(w): return re.sub(r"[\s\-]+", " ", w.lower()).rstrip("s")


def compare(ad, cv, F):
    A, C = ask_lines(ad), lines_of(cv)
    cvh = [(l, hits(F, l)) for l in C]
    top3, allcv, allad = " ".join(summary_lines(C)), "\n".join(C), "\n".join(A)
    fam, blind, new = {}, [], {}
    for l in A:
        h = hits(F, l)
        if not h: blind.append(l)
        for k, v in h.items():
            d = fam.setdefault(k, {"n": 0, "words": [], "same_words": [], "line": l, "strong": False})
            d["n"] += 1; d["strong"] |= bool(v["same"])
            for w in v["same"] + v["near"]:
                if norm(w) not in map(norm, d["words"]): d["words"].append(w)
            d["same_words"] += [w for w in v["same"] if norm(w) not in map(norm, d["same_words"])]
        known = " ".join(w for v in h.values() for w in v["same"] + v["near"]).lower()
        for w in re.findall(r"(?:, |\(|/|\b(?:with|as|in|using|or|and|like|e\.g\.,?) )([A-Z][A-Za-z0-9+#.]{2,})", l) if len(l.split()) > 5 and len(l) < 400 else []:
            w = w.rstrip(".")
            if w.lower() not in known and w.lower() not in COMMON and not hits(F, w): new[w] = l
    for k, d in fam.items():
        ev = [(l, h[k]) for l, h in cvh if k in h]
        cvw = {norm(w) for _, x in ev for w in x["same"]}
        same_ev = [l for l, x in ev if x["same"]]
        exact = [w for w in d["same_words"] if norm(w) in cvw]
        named = [(n, any(p.search(allcv) for p in P)) for n, P in F[k]["_p"] if any(p.search(allad) for p in P)]
        d["products_missing"] = [n for n, ok in named if not ok]; d["products_ok"] = [n for n, ok in named if ok]
        isp = lambda w: any(p.search(w) for _, P in F[k]["_p"] for p in P)
        d["swap"] = [w for w in d["same_words"] if norm(w) not in cvw and not isp(w)]
        d["bucket"] = "SAME WORD" if exact and same_ev and d["strong"] else "SAME MEANING" if same_ev and d["strong"] else "NEAR" if ev else "MISSING"
        if d["products_missing"] and not d["products_ok"] and d["bucket"] != "MISSING": d["bucket"] = "OTHER TOOL"
        elif d["products_ok"]: d["bucket"] = "SAME WORD"
        if F[k].get("person"): d["bucket"] = "HAND CHECK"
        d["top"] = bool(hits(F, top3).get(k, {}).get("same"))
        best = next((l for l in same_ev if re.search(r"\d", l) and len(l) > 60), None) or next((l for l in same_ev if len(l) > 60), None) or (ev[0][0] if ev else "")
        d["cv_line"] = best; d["name"] = F[k]["name"]
        d["num"] = bool(re.search(r"\d", best)) or (k in NO_NUMBER and bool(same_ev))  # a degree or a language is a fact, it needs no number
    order = sorted(fam.items(), key=lambda x: (-x[1]["n"], x[0]))
    return {"ask_lines": len(A), "read": len(A) - len(blind), "blind": blind, "new_words": dict(sorted(new.items())), "families": dict(order)}


def summary_lines(C):
    i = next((i for i, l in enumerate(C) if re.fullmatch(r"(professional )?(summary|profile|about)", l.strip(), re.I)), -1)
    return C[i + 1:i + 4] if i >= 0 else C[:4]


def score(m, R):
    """50 musts + 20 top lines + 10 same words + 10 numbers + 10 title. Always rounded half up."""
    M = m["musts"]; T = [R["families"].get(k, {"top": False, "bucket": "MISSING", "num": False}) for k in m["top5"][:5]]
    p = {"musts": 50 * sum(x["proven"] for x in M) / len(M), "first_3_lines": 4 * sum(bool(t["top"]) for t in T),
         "same_words": 2 * sum(t["bucket"] == "SAME WORD" for t in T), "numbers": 2 * sum(bool(t["num"]) for t in T),
         "title": 10 if m.get("title_true") else 0}
    return {"total": int(sum(p.values()) + .5), "parts": p}


def main():
    a = argparse.ArgumentParser(); a.add_argument("--ad", required=True); a.add_argument("--cv", required=True, nargs="+", help="the CV text, then the confirmed facts file if you have one")
    a.add_argument("--musts"); a.add_argument("--json", action="store_true")
    a.add_argument("--families", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "word_families.json"))
    x = a.parse_args(); F = load(x.families)
    R = compare(open(x.ad, encoding="utf8").read(), "\n".join(open(c, encoding="utf8").read() for c in x.cv), F)
    if x.musts: R["score"] = score(json.load(open(x.musts, encoding="utf8")), R)
    if x.json: print(json.dumps(R, ensure_ascii=False, indent=1, sort_keys=True)); return
    print(f"Read {R['read']} of {R['ask_lines']} ad lines.\n")
    act = {"SAME WORD": "keep", "SAME MEANING": "the CV proves it in other words", "NEAR": "ask the person first", "MISSING": "real gap, or ask", "OTHER TOOL": "the CV has another tool of this kind. Never swap names. Ask", "HAND CHECK": "compare the level or the number by hand"}
    for d in R["families"].values():
        miss = f". Not on the CV: {', '.join(d['products_missing'])}" if d["products_missing"] else ""
        print(f"{d['bucket']:13} x{d['n']}  {d['name']}: ad says \"{', '.join(d['words'][:4])}\" -> {act[d['bucket']]}" + ((". Ad is in another language: keep the CV line" if all(HEB.search(w) for w in d["swap"]) else f". Words to use: {', '.join(d['swap'][:4])}") if d["bucket"] == "SAME MEANING" and d["swap"] else "") + miss)
    if R["blind"]: print("\nLINES I COULD NOT READ (a person must look):"); [print(" -", b) for b in R["blind"]]
    if R["new_words"]: print("\nNEW WORDS (add to a family, or ignore):", ", ".join(R["new_words"]))
    if x.musts: print("\nCV MATCH", R["score"]["total"], R["score"]["parts"])


if __name__ == "__main__": main()
