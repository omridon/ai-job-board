# AI Job Board (demo)

A personal job board that AI agents keep up to date, so a job seeker spends time on the best roles, not on searching.

This repo holds the **demo**: the page code and **made-up sample data**. No real person, company pipeline, CV or recruiter is in it.

Live demo: https://claude.ai/artifact/8Ff5aJhnxwaXrWozpN6CKi

## How it works (one line per step)

1. **Collect** - scheduled AI tasks read job sites, company career pages (ATS feeds), email job alerts and WhatsApp groups 4 times a day.
2. **Stage** - every new lead lands in one inbox table (a Notion database). Many writers, one reader.
3. **Check** - one task opens each lead in a real browser, checks it is still live, removes duplicates and scores the fit against the CV.
4. **Serve** - only that one task writes to the board: a single web page plus one JSON data file.
5. **Analyze** - the same JSON loads into DuckDB for SQL: funnel by status, CV match, which sources pay off.

## Where things live

| Part | Where | Notes |
|---|---|---|
| Board page | `board/index.html` | One self-contained HTML file. Hosted as a Claude artifact. |
| Board data | `board/data/snapshot.json` | The single source of truth the page reads. Demo data here. |
| Lead inbox (staging) | Notion database | Not in this repo. |
| Agents and schedules | Claude scheduled tasks | Cloud tasks for APIs and email; one browser task on the owner's PC. |
| Analytics DB | `db/` (DuckDB) | Built from the JSON with `db/build_duckdb.py`. |

## What the board shows

15 tabs: Map, Profile, LinkedIn, Dashboard, Now, Jobs, Not Sent Yet, Ghosts, Company, Recruiters, Channels, Screening, Gap, Assets, Rules.

- **Now** lists every running process by date (Coming Up) and the best new roles since yesterday.
- **LinkedIn** compares the job ads, the CV and the profile.
- **Gap** counts what the ads repeat and where the CV does not say it.
- **Assets** keeps saved posts, websites and files, sorted by topic.
- **Your choices teach the board:** it reads which roles you send and which you mark "Not for me", and shows a hint on new cards. It never changes the Fit score and never hides a job.
- **Practice** on every job card: 5 questions built from the job's own needs, with a simple word check.
- **Dashboard** checks if the score works, sends per week and time to answer.

The sample dates move with today, so the demo never looks old. The DuckDB file keeps the fixed dates.

## Run the DuckDB part

```
pip install duckdb
python db/build_duckdb.py board/data/snapshot.json db/demo_job_board.duckdb
duckdb db/demo_job_board.duckdb < db/queries.sql
```

Tables: `jobs` (one row per posting) and `job_requirements` (one row per top-5 requirement of a posting).

## Quick start

Open [STARTER_KIT.md](STARTER_KIT.md), copy the starter prompt into your AI assistant, attach your CV, and follow the steps.

## Build your own in 4 steps

1. Fill `templates/about_me.md` with `prompts/01_fill_about_me.md` (your AI assistant interviews you from your CV).
2. Start your board from `templates/empty_board.json`.
3. Schedule the collectors with `prompts/02_collect_leads.md` and one board writer with `prompts/03_board_writer.md`.
4. Once a week, run `prompts/04_close_ghosts.md`.

## The skill

`skill/SKILL.md` is the agent skill behind the board: rules, row fields, the steps of one run, ghost scoring and health checks. Fill in your own values at the top and give it to your AI assistant.

## Rules the agents follow

- Read only on job sites. Agents never apply, message or connect. The person sends every CV.
- A role is "ready" only after a live check in a browser in the same run.
- The CV match counts only true facts from the CV. A gap stays a gap.
- Real data stays private. The public demo uses sample data only.

## License

MIT. See [LICENSE](LICENSE). The sample data is made up and free to reuse.

## Status

Demo version 2026-12-23. Built with Claude.
