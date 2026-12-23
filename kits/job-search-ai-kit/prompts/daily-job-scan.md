# Daily job scan prompt

Run this as a scheduled task that fires every morning (for example in Claude, or any AI tool with scheduled tasks and web access). Fill in the blanks once. It works best with a spreadsheet the task can read and write; otherwise ask it for a table in the reply.

---

Every morning, find new job openings for me and score them.

**What I'm looking for**
- Titles: [e.g. BI analyst, data analyst, product analyst, analytics team lead]
- Seniority: [e.g. senior IC or team lead; not junior]
- Locations and work mode: [e.g. city A or B, hybrid only; near-home cities on-site is fine]
- Deal-breakers: [e.g. salary below X if stated, more than N office days, relocation]

**Where to look**
- Careers pages of the companies in my list: [link to a sheet of companies, or paste names]
- Job sources that list the employer's own link: [e.g. Built In, local tech job boards]
- Skip LinkedIn and Glassdoor (they block automated reading) and skip repost or scraper boards: they show stale roles.

**Rules**
1. Only add an opening if it's live on the employer's own careers site or applicant tracking system. Use that URL and check that it loads.
2. Skip anything already in my tracker. Re-check the openings already listed and mark ones taken down as "Closed" with the date.
3. Score each new opening against my CV [attached / in my cv-tailoring skill] with this scale: 80%+ apply today; 50 to 75% apply, gaps named; under 50% skip. Add a one-line "Why".
4. If I've given you a list of my connections, name anyone who works at that company as a possible referral. Never message anyone.

**Output**
Add each new opening as a row: date found, company, role, location and work mode, link, match %, why, possible referral. Then reply with a short summary: how many new openings, the top three by match % with one line each, and anything closed since yesterday. If nothing new, say so in one line.
