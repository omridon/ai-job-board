"""Read The Directory (thedirectoryil.dev, free open API, no key) and compare it with a job board file.

What it does
1. Reads every open job in Israel or remote from the API (about 9 calls a run).
2. Writes j["dir"] on ready and applied rows it can match: days open, ghost risk, last day seen.
3. Writes meta["dir"]: layoffs in the last 12 months and the last funding round of companies on the board.
4. Lists new data jobs that are not on the board, for the lead inbox.
5. Keeps the map position of the office for companies on the board, when The Directory has it (asked once in 30 days).
It never adds, closes or deletes a row, and it never changes a status.

Use:  python3 tools/directory_feed.py --board snapshot.json --out new.json --leads leads.json
Data: The Directory by Adam Morad and Yaar Or, free to use. Keep the credit link on the page.
"""
import argparse, csv, io, json, re, sys, time, urllib.request
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
API = "https://israel-startup-directory.vercel.app/api/v1"
FAMILY = re.compile(r"analyst|analytics|\bBI\b|business intelligence|data (lead|team lead)|head of data|\bAI engineer|אנליסט", re.I)
LOWER = re.compile(r"data (engineer|scien)", re.I)
AVOID = re.compile(r"FP&A|financ|junior|student|intern\b|entry|cyber|cyops|\bSOC\b|\bGRC\b|\bMDR\b|threat|security analyst|intelligence analyst|credit|underwriting", re.I)
ID = re.compile(r"\d{7,}|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f-]{22}|\b[0-9A-F]{2}\.[0-9A-F]{3}\b")
COMEET = re.compile(r"comeet\.com?/jobs/[^/]+/[0-9A-F]{2}\.[0-9A-F]{3}(?=/)", re.I)


def ids(text):
    """Job numbers in a text. A Comeet link holds the company code first, so cut it: it is not a job number."""
    return ID.findall(COMEET.sub("", text or ""))


n = lambda s: re.sub(r"[^a-z0-9א-ת]", "", (s or "").lower())
co = lambda c: n(re.sub(r"\s*\(.*|\.io\b|\.ai\b|\.com\b|\b(israel|technologies|ltd)\b", "", (c or "").lower()))
ti = lambda t: n(re.sub(r"\s*\(.*", "", t or ""))


def get(url, tries=4):
    """One polite call. Too many calls return a web page, so wait and try again."""
    for i in range(tries):
        try:
            r = urllib.request.Request(url, headers={"User-Agent": "ai-job-board (github.com/omridon/ai-job-board)"})
            b = urllib.request.urlopen(r, timeout=40).read().decode("utf8")
            if not b.lstrip().startswith("<"): time.sleep(1.1); return b
        except OSError as e: print("retry", i + 1, str(e)[:80], file=sys.stderr)
        time.sleep(15 * (i + 1))
    raise SystemExit("The Directory did not answer. Nothing was written.")


def all_roles():
    out, url = [], API + "/roles?place=telAviv,ramatGan,israelOther,remote&limit=200"
    while url:
        d = json.loads(get(url)); out += d["data"]; url = d["links"].get("next")
    if len(out) != d["meta"]["total"]: raise SystemExit(f"Read {len(out)} of {d['meta']['total']} jobs. Nothing was written.")
    return out


def feed(board, roles, companies, headlines, today):
    """Pure step: no network. Returns the counts and the leads, and edits the board in place."""
    jobs, by_id, by_co = board["jobs"], {}, {}
    for r in roles:
        for x in set(ids(r["id"] + " " + r["url"])): by_id.setdefault(x, []).append(r)
        by_co.setdefault(co(r["company"]["name"]), []).append(r)
    year, facts, seen, changed, gone, used, slugs = str(date.fromisoformat(today) - timedelta(days=365)), {}, 0, [], [], set(), {}
    csvc = {co(c["name"]): c for c in companies}
    was_co = (board["meta"].get("dir") or {}).get("co") or {}
    lay = {}
    for h in headlines:
        if h["type"] == "layoffs" and (h["publishedDate"] or "") >= year:
            k = co(h["company"]["name"])
            if h["publishedDate"] > lay.get(k, {}).get("d", ""): lay[k] = {"d": h["publishedDate"], "t": h["title"], "u": h["url"]}
    for j in jobs:
        k, same = co(j["company"]), by_co.get(co(j["company"]), [])
        r = next((x for x in same if ti(x["title"]) == ti(j["title"])), None)
        # A number counts only when one job of the same company has it.
        r = r or next((by_id[x][0] for x in ids(" ".join([j.get("link") or "", j["title"]])) if len(by_id.get(x, [])) == 1 and co(by_id[x][0]["company"]["name"]) == k), None)
        if r: used.add(r["id"])
        if j["status"] not in ("ready", "applied", "interviewing"): j.pop("dir", None); continue
        if k in csvc or k in lay:
            c, f = csvc.get(k, {}), {}
            if c.get("last_round_date"): f["fund"], f["fd"] = c.get("last_round_type") or "Round", c["last_round_date"]
            if k in lay: f["lay"] = lay[k]
            nm = re.sub(r"\s*\(.*$", "", j["company"]).strip()
            for x in ("geo", "geo_at"):
                if x in was_co.get(nm, {}): f[x] = was_co[nm][x]
            if f: facts[nm] = f
            if c.get("slug"): slugs[nm] = c["slug"]
        old = j.get("dir") or {}
        if r:
            seen += 1; j["dir"] = {"id": r["id"], "open": r["openDays"], "risk": r["ghostRisk"], "seen": today, "t": r["title"], "u": r["url"]}
            if old.get("t") and ti(old["t"]) != ti(r["title"]) : j["dir"]["was"] = old["t"]; changed.append((j["company"], old["t"], r["title"]))
            elif old.get("was"): j["dir"]["was"] = old["was"]
        elif old.get("id"):  # it was on the employer's page before, and now it is not
            if not old.get("gone"): gone.append((j["company"], j["title"])); old["gone"] = today
            j["dir"] = old
    near = lambda a, b, m: a == b or (min(len(a), len(b)) >= m and (a.startswith(b) or b.startswith(a)))  # "Brightmoor" = "Brightmoor Labs"
    known = [(co(j["company"]), ti(j["title"])) for j in jobs]
    on_board = lambda r: any(near(co(r["company"]["name"]), c, 5) and near(ti(r["title"]), t, 12) for c, t in known)
    leads = [{"company": r["company"]["name"], "title": r["title"], "url": r["url"], "city": r["location"], "open": r["openDays"], "risk": r["ghostRisk"], "main": bool(FAMILY.search(r["title"]))}
             for r in roles if r["id"] not in used and (FAMILY.search(r["title"]) or LOWER.search(r["title"])) and not AVOID.search(r["title"]) and not on_board(r)]
    leads.sort(key=lambda x: (not x["main"], bool(re.search("engineer", x["title"], re.I)), x["open"] or 0))
    board["meta"]["dir"] = {"at": today, "roles": len(roles), "matched": seen, "co": facts}
    return {"roles": len(roles), "matched": seen, "changed": changed, "gone": gone, "leads": leads, "slugs": slugs}


def offices(board, slugs, today, read):
    """Office position per company. Only a real office counts, not a registered address."""
    facts, limit = board["meta"]["dir"]["co"], str(date.fromisoformat(today) - timedelta(days=30))
    for nm, slug in slugs.items():
        if facts.get(nm, {}).get("geo_at", "") > limit: continue
        a = read(slug) or {}; f = facts.setdefault(nm, {}); f["geo_at"] = today; f.pop("geo", None)
        if a.get("kind") == "office" and a.get("geo"): f["geo"] = {"lat": round(a["geo"]["lat"], 4), "lng": round(a["geo"]["lng"], 4), "city": a.get("city")}


if __name__ == "__main__":
    a = argparse.ArgumentParser(); [a.add_argument(x, required=True) for x in ("--board", "--out", "--leads")]; a = a.parse_args()
    board = json.load(open(a.board, encoding="utf8")); count = len(board["jobs"]); before = [(j["id"], j["status"]) for j in board["jobs"]]
    state = lambda: json.dumps([[j.get("dir") for j in board["jobs"]], (board["meta"].get("dir") or {}).get("co")], sort_keys=True); old = state()
    roles = all_roles(); companies = list(csv.DictReader(io.StringIO(get(API + "/companies.csv")))); heads = json.loads(get(API + "/headlines?type=layoffs&limit=200"))["data"]
    today = str(datetime.now(ZoneInfo("Asia/Jerusalem")).date()); R = feed(board, roles, companies, heads, today)
    offices(board, R["slugs"], today, lambda slug: json.loads(get(API + "/companies/" + slug))["data"].get("address"))
    assert len(board["jobs"]) == count and before == [(j["id"], j["status"]) for j in board["jobs"]], "a row or a status changed"
    json.dump(board, open(a.out, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":")); json.dump(R["leads"], open(a.leads, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print(f"Read {R['roles']} jobs. Matched {R['matched']} board rows. New leads {len(R['leads'])} ({sum(x['main'] for x in R['leads'])} analyst titles).")
    print("BOARD CHANGED:", "yes" if state() != old else "no")
    for c, o, t in R["changed"]: print("CHANGED |", c, "|", o, "->", t)
    for c, t in R["gone"]: print("GONE |", c, "|", t)
