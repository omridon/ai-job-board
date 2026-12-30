# AI Job Board (demo)

A personal job board that AI agents keep up to date, so a job seeker spends time on the best roles, not on searching.

This repo holds the **demo**: the page code and **made-up sample data**. No real person, company pipeline, CV or recruiter is in it.

Live demo: https://claude.ai/artifact/8Ff5aJhnxwaXrWozpN6CKi

**Want your own? Start here: [START_HERE_prompt.md](START_HERE_prompt.md).** One prompt, one step at a time, no code.

## How it works (one line per step)

1. **Collect** - scheduled AI tasks read job sites, company career pages (ATS feeds), email job alerts and WhatsApp groups 4 times a day.
2. **Stage** - every new lead lands in one inbox table (a Notion database). Many writers, one reader.
3. **Check** - one task opens each lead in a real browser, checks it is still live, removes duplicates and scores the fit against the CV.
4. **Serve** - only that one task writes to the board: a single web page plus one JSON data file.
5. **Analyze** - a small pipeline loads the board and your lists into DuckDB. You get three clean tables: jobs, companies, people.

## Where things live

| Part | Where | Notes |
|---|---|---|
| Board page | `board/index.html` | One self-contained HTML file. Hosted as a Claude artifact. |
| Board data | `board/data/snapshot.json` | The single source of truth the page reads. Demo data here. |
| Lead inbox (staging) | Notion database | Not in this repo. |
| Agents and schedules | Claude scheduled tasks | Cloud tasks for APIs and email; one browser task on the owner's PC. |
| Analytics DB | `db/` (DuckDB) | Jobs, companies and people. Built with `db/pipeline/run.py`. Demo sources, made-up names only. |
| Job Search AI Kit | `kits/job-search-ai-kit/` | A full copy of Noa Gutman's kit: CV tailoring, interview prep, call debrief, outreach templates. |

## What the board shows

Home, Dashboard, 5 doors, then the Org Chart and the Map on the far right. Everything else opens only when you ask for it.

| Top bar | What is inside |
|---|---|
| **Home** | Three questions: Where do we stand? Are we OK? Where are we going? Plus one line to close the loop. |
| **Dashboard** | One screen: what was sent, a line of CVs sent per day, week or month with its average (weeks run Sunday to Saturday, Israel time), the share that got an answer next to the share that got none, the funnel with a "did not pass" column, where you did not pass, and 5 things to do now. Filter by period and role. The rest is folded. |
| **Jobs** | To Send, Commute Map, Do I Know Someone?, Company, All Jobs |
| **In Progress** | Conveyor Belt, Ghosts |
| **Playbook** | What to do at each step, My Files, Profile, LinkedIn, My Websites, Glossary |
| **Results** | Screening, Gap |
| **Behind the Scenes** | Daily Log, Channels, Recruiters, Not Sent Yet, Rules |
| **Org Chart** | The person and the agents, who does what, with lines from the top down. |
| **Map** | The whole board as a tree. Tap a box to open it. |

- **Tiles** look like a film app. Each door has one color and each page has one icon. On job tiles the picture tells the kind of job: a chart = analyst, a chess knight = lead or manager, a network = data scientist, a cube = data or BI engineer.
- **To Send** starts with four buttons. **Fresh** is Fit 80 and up and live 7 days or less, newest first. **Send** is Fit 80 and up. **Referral First** is Fit 70 to 79. **Do Not Send** is Fit under 70, or a role you already sent. Fit is the share of must-haves you can prove, and 80 is the gate. CV match is a hint and does not stop a job. The gate is a rule of thumb, not a proven one: check it on your own results.
- **Every job shows** how long it is live, which channel brought it, and how many people clicked Apply when LinkedIn shows it. "Or more" means the ad has no first date, so the board counts from the day it first saw it.
- **Two labels on every job** say it at once: did I apply there before, and which CV do I need (two-pager is enough, one-pager ready, or one-pager to build). The colours mean: green go, orange act, red stop.
- **Click a job** and a side panel opens. It shows the CV match, the fit, the commute and who you know. Everything else is folded.
- **Commute Map** puts one dot per open job on a real map. Move the slider to see only jobs up to 40 minutes away. Dots move apart, so none hides another. The numbers live in `data/facts.json`. Set `meta.home` to the middle of your city if the board is public. The roads in `data/map.json` cover central Israel, © OpenStreetMap contributors, ODbL.
- **Playbook** has 8 steps, from the CV to the offer. Each step has one goal and 3 things to do. Tips and files open below.
- **Org Chart** shows who does what: the person, the agents and the second opinions.
- **Map** draws the board as a tree. Every place has one name and one code. Paste [MAP.md](MAP.md) in your chat before you talk about the board.

<details>
<summary>More about the parts</summary>

- **Daily log** (Behind the Scenes) stamps every click with date and time, day by day. "I followed up" moves the next check 7 days.
- **Conveyor Belt** shows every running process as a box: which step it is at, what comes next, and where the others stopped. Every sent CV is a small colored box in the pile. A small calendar holds job events only.
- **I worked there** is a light blue label for jobs at an old employer. The board parks them by itself. List yours in `meta.past_employers`.
- **Do I Know Someone?** shows how many people you know at each company with an open job, and one tap opens your own LinkedIn connections there. Counts only, never names. It reads nothing from LinkedIn by itself. **Write to 3 People Today** picks three companies where a good job is open and you know someone. You copy a short message, add the name and send it yourself.
- **Company facts** on each card: people, startup or public, money raised, and office days. They live in `data/facts.json` (`co`), each with its source. Office days read from the full ad go in `days`, by job id. `mode` on a job (Hybrid, Remote, On-site) comes only from the ad. If it is not known, the card says so.
- Search with `mode:hybrid` or `startup:yes`.
- **Channels** also has **Target Companies**: your own company lists, which ones have a job feed, open roles and analyst titles. The demo uses made-up companies and lists (`TCO` in the page).
- **LinkedIn** compares the job ads, the CV and the profile.
- **Gap** counts what the ads repeat and where the CV does not say it.
- **My Files** (in the Playbook) keeps saved posts, websites and files, sorted by topic. One button shows only the CV bookmarks. It also has a database map (ERD): how the companies, jobs and people tables connect.
- **My Websites** (in the Playbook) lists every page about you and what each one still needs, so all of them say the same thing.
- **Search** sits next to the Map. Type a company, a title, a person, a file, a word from an ad or a glossary word, and jump straight to it. Paste a whole job ad to see if it is already on the board. Press / to start. To search inside full ads, put their words in `data/ad_words.json` as `{"job id": "words of the ad"}`.
- **Glossary** (in the Playbook, and a button on Home) has 130 words from data job ads and from a meetup on AI agents (December 2026). Pick a group and its tiles open: Analytics, Data Governance, Data Engineering, Data Science, AI Engineering, or The Person They Want. Each tile shows the other names of the word. Tap it for the plain meaning, what it gets mixed up with, an example and a line to say out loud. Count the words in all open ads, or only in the ads you sent a CV to. The same words pop up inside each job. **Practice** runs on the same page, 10 words at a time: spot the word, tell it apart, say it out loud. Progress stays in your browser. If your board has a database, keep the paths `practice` and `mentor` readable by the owner only: `practice` saves your progress, and `mentor/tips` can hold your own private notes per word. In the demo, the counts are made up.
- **Your choices teach the board:** it reads which roles you send and which you mark "Not for me", and shows a hint on new cards. It never changes the Fit score and never hides a job.
- **Match** on every open job: 80% must-haves (Fit) and 20% soft skills from the ad. The 80 and 20 are a choice, not a proven rule. Soft skills count only when the full ad is saved.
- **The learner** (on the Dashboard) counts which kinds of jobs got an answer. It tests itself on old answers first. It moves no score until it scores 65 of 100 or more, with at least 30 replies in the test.
- **Practice** on every job card: 5 questions built from the job's own needs, with a simple word check.
- **Dashboard** opens with a simple funnel: sent, got an answer, first step, interview, home test, final HR, offer, each with a number and a percentage. It works in any order: some companies start with a home test, so each step is counted on its own. It also checks if the score works, sends per week and time to answer.

</details>

The sample dates move with today, so the demo never looks old. The DuckDB file keeps the fixed dates.

## Run the DuckDB part

Open `db/demo_job_board.duckdb` in DBeaver or DuckDB. Start with `db/pipeline/start_here.sql` (six queries).

To build your own:

```
pip install duckdb
mkdir my_sources
cp db/demo_sources/*.csv my_sources/
cp board/data/snapshot.json my_sources/board_snapshot.json
python db/pipeline/run.py my_sources my_job_search.duckdb
```

Then swap the demo files for yours. Only `board_snapshot.json` is required. LinkedIn's own `Connections.csv` works as it is, and emails in it are not loaded.

| Where | What |
|---|---|
| `jobs`, `companies`, `people` | One row per job ad, per company, per person. `companies` also counts the jobs and the people. |
| `job_steps`, `job_requirements`, `job_status_history` | Interview steps, top needs of each ad, status by load. |
| `companies_to_discover` | Companies from a directory file that you do not have yet. |
| `recruiters`, `people_i_know` | The same people, already filtered: recruiters only, and friends, past colleagues, mentors and connections. |
| `edits.companies`, `edits.people` | Type your notes here. A refresh never overwrites them. |
| `ops.checks`, `ops.load_log` | What needs your eye, and what was loaded. |

How it works: raw (as it came) > clean (one name per company) > final tables > checks. If a check that protects the data fails, your old file stays as it was.

Your real file holds names of people. Keep it on your computer, never in a public repo.

## How the matchmaking works, and why it does not miss a word

Ads use many words for one skill. `tools/word_families.json` holds the word families, in English and Hebrew.

| The ad's word is | What happens |
|---|---|
| Same word on the CV | Keep the line |
| Same meaning, other words (A/B test = split test) | Use the ad's word, because the CV proves it |
| Another tool of the same kind | Never swapped. Looker is not Tableau |
| Related, not equal | Ask the person first |
| Missing | A real gap. It stays a gap |
| A line with no known word | Shown to the person. Nothing is skipped in silence |

Two small programs do the checking. No AI and no internet inside, so the same input gives the same answer.

```
python3 tools/match_words.py --ad ad.txt --cv base_cv.txt
python3 tools/cv_check.py --page onepager.txt --sources base_cv.txt facts.txt --ad ad.txt --trace
python3 tools/test_tools.py
```

- `directory_feed.py` reads open jobs of Israeli startups from [The Directory](https://thedirectoryil.dev) (open API, no key, by Adam Morad and Yaar Or). It adds job age, ghost risk and layoff news to your board file and lists new jobs. It never changes a status. Run: `python3 tools/directory_feed.py --board snapshot.json --out new.json --leads leads.json`
- `match_words.py` compares an ad with a CV. With a must-have list it also adds up the CV match score.
- `cv_check.py` checks a tailored CV: every line has a source line, every number and tool is in the sources, no stock phrases, nothing copied from the ad.
- An AI may still read the ad and list the must-haves. Ask it for a quote from the ad next to each one.
- Limits: the word list is a start, not a full dictionary. It was built on 13 real ads for data jobs. On 5 ads it had not seen, it read 30 of 34 lines and listed the other 4 for a person. Add the words of your field.

## The three questions, silo architecture and evals

**Three questions for any dashboard or stakeholder:** Are we OK? Where are we going? Did we close the loop? On this board the stakeholder is the job seeker.

**Silo architecture:** each agent has one job and its own lane, they share one board, and the person decides. In data a "silo" is usually a bad word; here it only means clear lanes. The Map page shows the org chart.

```
Scouts (social posts, LinkedIn, WhatsApp, career pages)
   -> Inbox (Notion): every new lead lands here
   -> Curator checks: still open? seen before? applied before? do I fit?
   -> Job Board: scored and ranked
   -> Me: I press send
My answers go back to the board. That closes the loop.
```

**Matchmaking with soft skills:** Match = 80% must-haves + 20% soft skills. Example: 0.8 x 86 + 0.2 x 83 = 85. An AI reads the full ad and tags up to 8 soft skills (communication, teamwork, ownership, care for detail, business sense, problem solving, leading people, fast pace). Without the full ad, Match is only the must-haves. The job panel also shows the soft words a simple finder saw in the saved ad text, such as "diligent". The finder is for display and does not change the score.

**Evals (testing the AI):**

| When | Check |
|---|---|
| Today | Rules in code: page still open, no duplicate, applied before, math shown |
| Today | Real results: do high-score jobs answer more often? |
| Next, not built | Golden set: a few ads marked by hand, as the answer key |
| Next, not built | A second AI as judge, after it agrees with those marks |

## Build your own (no code needed)

1. Open [START_HERE_prompt.md](START_HERE_prompt.md).
2. Copy the prompt into a new chat with your AI assistant and attach your CV.
3. It interviews you first: about 10 short questions, one at a time. Your answers decide how your board is built.
4. Follow it one step at a time. After step 2 you already have your first job scored. You can stop after any step and keep what works.

Prefer files? Start from `templates/about_me.md` and `templates/empty_board.json`, and use the prompts in `prompts/` (`00_context_interview.md` runs only the interview, `05_tailor_cv.md` makes a one-page CV from your own lines).

## The skill

`skill/SKILL.md` is the agent skill behind the board: rules, row fields, the steps of one run, ghost scoring and health checks. Fill in your own values at the top and give it to your AI assistant.

## Also in this repo: Job Search AI Kit, by Noa Gutman

The board finds and tracks the roles. Noa's kit helps with the part after that: the CV, the first message, the interview and the debrief. It is copied here unchanged, with her MIT license.

- Read it here: [kits/job-search-ai-kit](kits/job-search-ai-kit/README.md)
- The original, always the newest: https://github.com/NoaHoffer/job-search-ai-kit

## Rules the agents follow

- Read only on job sites. Agents never apply, message or connect. The person sends every CV.
- A role is "ready" only after a live check in a browser in the same run.
- The CV match counts only true facts from the CV. A gap stays a gap.
- A tailored CV is made of the person's own lines. Notes from webinars, courses and prep are never CV facts.
- Real data stays private. The public demo uses sample data only.

## Credits

- [Noa Gutman](https://github.com/NoaHoffer/job-search-ai-kit): Job Search AI Kit (MIT), copied in `kits/`.
- [Agent4Job](https://agentforjob.com) by Elia Ben Knaan: ideas for the job cards. No code was copied.

## License

MIT. See [LICENSE](LICENSE). The sample data is made up and free to reuse. The kit in `kits/job-search-ai-kit` keeps its own MIT license and copyright (Noa Gutman).

## Status

Demo version 2026-12-30. Built with Claude.
