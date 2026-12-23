# Job Search AI Kit

Run your job search like a project. This kit holds the prompts, Claude skills and templates I built and used during my own search as a data and analytics professional, made generic so anyone can use them.

The idea behind it: **let AI run the system, and put your own energy into people.** AI tailors the CV, scores the fit, preps the interview and scans for openings. You spend the time you save on referrals, hiring managers and real conversations.

> Built by [Noa Gutman](https://www.linkedin.com/in/noa-gutman-33866712b). Shared after a talk for the TechGym analytics community. Feedback and pull requests are welcome.

## What's inside

| Folder | What it is | When to use it |
|---|---|---|
| [`skills/cv-tailoring`](skills/cv-tailoring/SKILL.md) | Claude skill: scores your fit for a job ad, builds a tailored one-page CV, drafts outreach | Every time you see a job you might apply to |
| [`prompts/fit-check.md`](prompts/fit-check.md) | The fit check and tailored CV as a single paste-in prompt, for any AI chat | If you don't use Claude skills |
| [`skills/interview-prep`](skills/interview-prep/SKILL.md) | Claude skill: builds a prep file fitted to the interviewer, the job ad and the call length | Before every interview |
| [`prompts/interview-prep.md`](prompts/interview-prep.md) | The same idea as a single paste-in prompt, for any AI chat | If you don't use Claude skills |
| [`prompts/call-debrief.md`](prompts/call-debrief.md) | Turns your notes or transcript from a call into lessons and next steps | Right after every call |
| [`prompts/daily-job-scan.md`](prompts/daily-job-scan.md) | A prompt for a scheduled daily task that finds and scores new openings | Set up once, runs every morning |
| [`templates/job-tracker.csv`](templates/job-tracker.csv) | A tracker with the columns that turned out to matter | Import into Google Sheets or Excel |
| [`templates/community-ask.md`](templates/community-ask.md) | A post asking your communities for a connection at a company | Before you apply anywhere |
| [`templates/hiring-manager-note.md`](templates/hiring-manager-note.md) | A short direct message to a hiring manager | After you apply |

## Start in 30 minutes

1. **Fill in your facts bank.** Open `skills/cv-tailoring/SKILL.md` and fill in the "Facts bank" and "Never claim" sections with your real experience. This is the step that matters most: the AI may only use what is written there.
2. **Add the skills to Claude.** Download this repo as a ZIP (green **Code** button, then **Download ZIP**). Zip each folder under `skills/` on its own, then in Claude go to **Settings > Capabilities > Skills** and upload it. Or paste the file's text into a Claude Project's instructions. (Menu names change from time to time; search Claude's help for "skills" if you can't find them.)
3. **Try it on one job ad.** Paste a job link or a screenshot of the ad and ask: "Assess my fit and tailor my CV."
4. **Copy the tracker.** Import `templates/job-tracker.csv` into a spreadsheet and log every role you look at, including the ones you skip.
5. **Set up the daily scan** (optional). Fill in the blanks in `prompts/daily-job-scan.md` and run it as a scheduled task in any AI tool that supports one.

## How the pieces fit together

Four stages, with one tracker under all of them:

| 1. Find | 2. Apply | 3. Connect | 4. Interview |
|---|---|---|---|
| Rules, a target company list, a daily scan and a manual search | An honest fit score and a CV tailored to each role | Never apply cold: your network, communities, hiring managers | A prep doc per interviewer and a debrief after every call |
| `prompts/daily-job-scan.md` | `skills/cv-tailoring`, `prompts/fit-check.md` | `templates/community-ask.md`, `templates/hiring-manager-note.md` | `skills/interview-prep`, `prompts/interview-prep.md`, `prompts/call-debrief.md` |

**Track** runs across every stage: one tracker, one line per update, and a funnel that shows where it leaks (`templates/job-tracker.csv`).

AI does the heavy lifting in Find, Apply, Interview and Track. Connect is all you, and it's where the best leads come from.

## Ground rules this kit is built on

- **Truthful only.** Every skill works from a facts bank you write. The AI reorders and rephrases your real experience; it never adds tools, numbers or titles you don't have. A "never claim" list catches the tools it likes to slip in.
- **Honest fit scores.** 80%+: apply today, with a tailored CV and a warm path in. 50 to 75%: apply, and name the gaps to yourself before the interview does. Under 50%: skip, and spend the hour on a better lead. Ask for the gaps, not a compliment.
- **Look before you send.** Check every CV yourself: one page, no orphan words, roles in reverse order, links that work, nothing from the never-claim list.
- **Never apply cold.** Ask your communities for a connection first, and message the hiring manager directly. These two habits got me more interviews than any CV change.

## Privacy

Keep your filled-in facts bank, tracker and call notes out of any public repo. If you fork this kit, make your copy private before you add personal details.

## License

MIT. Use it, change it, share it.
