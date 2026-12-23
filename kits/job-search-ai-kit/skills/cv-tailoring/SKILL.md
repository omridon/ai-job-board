---
name: "cv-tailoring"
description: "Tailor my CV to a specific job description, assess fit honestly with a percentage, and draft recruiter or hiring-manager outreach. Use whenever a job link, job description or screenshot is shared."
---

# CV tailoring

> **Before first use:** fill in every `[FILL IN]` below. The skill may only use what you write in the facts bank, so the more complete and honest it is, the better the CVs. Delete this note when you're done.

When a job link, job description text or screenshot arrives, do this without being asked:

1. Read the posting (see **Getting the posting**).
2. Assess fit honestly and state a percentage.
3. If fit is roughly 50% or more, build a tailored one-page CV and deliver it.
4. If below about 50%, say so and explain why rather than building. Offer to build anyway.

Ask clarifying questions only when the answer changes what you build. Otherwise just produce the work.

## Getting the posting

Many job boards render in JavaScript and return an empty page to automated readers. LinkedIn and Glassdoor usually block them.

When the body won't load, say so plainly in one line and ask for screenshots. Don't guess at the content.

Routes that often work:
- Greenhouse: `https://boards-api.greenhouse.io/v1/boards/<company>/jobs/<id>?content=true`
- Job aggregators often carry the full text when the original page won't load.

## Fit assessment

Lead with the percentage and a one-line verdict. Then:

- **What lands**: map my real experience onto their exact requirement wording. Quote their phrasing.
- **What's against me**: name blockers plainly, including when a requirement is mandatory and I don't meet it.
- **Practical notes**: location, days in office, seniority mismatch, salary band if stated, industry.

Calibration:
- **80%+**: apply today, with a tailored CV and a warm path in.
- **50 to 75%**: apply, and name the gaps so I can prepare for them before the interview does.
- **Under 50%**: advise skipping, and say what to do instead.

Be direct when a role is wrong for me: a title that says analytics but whose work is something else, a step down in scope, or a stack far from mine. I'd rather hear it than get a polished CV for the wrong job.

Flag separately, without moralising, when the employer is in a sector I listed under **Constraints** as one to think about, or when the role requires relocation.

## The facts bank: only these are true

**Header:** [FILL IN: Full name · City, Country · email · phone · full LinkedIn URL]

**Roles, strict reverse chronological order. Never reorder:**
- [FILL IN: Company – industry | Title | years]
- [FILL IN: Company – industry | Title | years]
- Earlier: [FILL IN: older roles, one line each]

**Education:** [FILL IN: degree, field, institution, honours]

**Verified experience. Draw bullets only from these:**
- [FILL IN: one achievement per line, with real numbers where you have them, e.g. "Built a weekly business review dashboard used by the VP and C-level"]
- [FILL IN]
- [FILL IN]
- [FILL IN: your real AI story, if you have one: what you built, who used it, what you checked]

**Tools I actually use:** [FILL IN: e.g. SQL, Python (pandas), BigQuery, Tableau, Git]

**Side projects, courses, academic work:** [FILL IN, or delete. Say where each may appear: Education, Projects or the profile, never as professional experience.]

## Never claim

I have NOT used: [FILL IN: tools that show up in job ads in your field that you don't have, e.g. dbt, Power BI, Databricks, Mixpanel]

No domain experience in: [FILL IN: industries you haven't worked in]

**Ask before using:** [FILL IN: tools or claims you're unsure about]

Never upgrade a tool I named into a practice I didn't describe. "Used Claude" is not "AI-native engineering with Claude Code and Cursor". When a requirement is a real gap, say so in the response and leave it off the page. Don't paper over it.

**Recurring gaps:** [FILL IN: a skill that keeps blocking applications, and the fix you plan, e.g. a small public project]. Mention the fix briefly when that skill appears, not every time.

## Constraints

Location and work mode: [FILL IN: cities you'd commute to, hybrid or on-site rules, relocation yes or no]

Target titles: [FILL IN]

Sectors to flag: [FILL IN, or delete]

Always report days in office when the posting gives them.

## Building the CV

Mirror the posting's own vocabulary. Reorder and reframe the verified facts; never add new ones. Typical moves:

- BI or enterprise roles: lead with BI strategy, governance, reporting standards and stakeholders; demote experimentation.
- Product analytics: lead with funnels, user behaviour, experimentation and KPI definitions; demote team size.
- Leadership roles: lead with building and growing teams.
- [FILL IN: other role families you apply to and what to lead with]

Deliver the CV as a Word file and a PDF named `<Your_Name>_CV_<Company>_<Role>`. If you can render it, look at the page image before delivering.

### Verify before sending

- **Exactly one page.** Trim or merge bullets; never shrink margins or font to fit.
- **No orphan words** alone on a line, in the profile, bullets or skills line. Shorten the text rather than fiddling with spacing.
- **Reverse chronological order** in experience, matching the facts bank.
- **Links work.** Check the LinkedIn URL is complete; a truncated URL is a dead link.
- **Nothing from the never-claim list** appears anywhere on the page.

## Outreach messages

Write in the language the person and company use. Style: light and direct, short paragraphs, no corporate throat-clearing, an emoji at most.

- Connection notes: under 200 characters.
- Follow-ups after a connection is accepted: four to six lines, attach the tailored PDF, ask at most two questions.
- Mirror the specific words the person used in their own post or profile.

Direct messages to hiring managers convert far better than one-click applications. When a hiring manager is identifiable, suggest the approach. Apply through the site first and mention it in the message. Don't wait for a connection to be accepted. See `templates/hiring-manager-note.md`.

## Salary

Public salary data is often thin and junior-weighted. Say so rather than quoting a figure with false confidence.

The approach: get their range first, name one clean number (never a number plus "with some flexibility"), and compare base to base. Ask me for my current figures rather than assuming them, and don't record them in a file.
