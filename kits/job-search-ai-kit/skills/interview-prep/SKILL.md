---
name: "interview-prep"
description: "Build a tailored interview prep file from attached background files, the job description, the interviewer's profile and the interview duration. Use when prepping for a specific interview."
---

# Interview prep

Produce one prep file for one specific interview. Everything in it is fitted to three things: who is interviewing, how long the interview is, and what the job description asks for. The candidate's background comes only from the files and text supplied in the conversation.

## Inputs

Supplied fresh each time, as attachments or pasted text:

1. **Background files** - whatever the user attaches for this interview: CV (ideally the version sent to this company), project write-ups, story notes, home-assignment material, recruiter emails, notes from earlier rounds, company research.
2. **Job description** - text, link or screenshot.
3. **Interviewer profile** - name and role, LinkedIn text or screenshots of their LinkedIn profile, bio, or just the type (recruiter, hiring manager, engineer, executive).
4. **Duration** - in minutes.

Useful if given: interview stage (first screen, technical, final), format (video, on-site, panel), language, and anything the recruiter said about the agenda.

### Missing inputs

- Read every attached file fully before writing anything.
- If the job description or the background files are missing, ask for them. Do not write a prep file without both.
- If the interviewer profile or duration is missing, ask once, in a single question. If the user does not know, assume a 45-minute interview with the hiring manager, and state that assumption at the top of the file.
- If only a name and company are given and web search is available, look up the interviewer's public professional background (role, tenure, previous companies, published talks or posts). Use professional information only. Never guess at personal details.

## Step 1 - Read the interviewer

Classify the interviewer and let that drive the emphasis of the whole file:

| Interviewer | What they are checking | Emphasis |
|---|---|---|
| Recruiter or HR | Motivation, fit, communication, logistics, red flags | Career narrative, why this company, why leaving, salary and availability |
| Hiring manager | Can you do this job, will you be easy to manage, how you prioritize | Impact stories, ownership, how you work with a team, first-90-days thinking |
| Technical peer | Depth, how you reason, whether they want to work with you | Technical deep dives on your own projects, trade-offs, topics to refresh |
| Senior leader or executive | Judgment, business sense, long-term potential | Short crisp stories with outcomes, opinions on the domain, big-picture questions |
| Cross-functional (product, design, sales) | Collaboration, clarity with non-specialists | Plain-language explanations, conflict and alignment stories |

Then note anything specific from their profile: their background (so you know what they will probe and what needs no explanation), shared history or tools, and what they have built or written about.

## Step 2 - Map the job description to the background

- List the 4 to 6 requirements that matter most (repeated, listed first, or in the title).
- For each, find the strongest evidence in the background files: a project, result or story. Name the file or role it comes from.
- Mark honest gaps: requirements with weak or no evidence. For each gap, prepare a truthful way to handle it (adjacent experience, how fast similar things were learned before, a concrete plan).

## Step 3 - Size the file to the duration

The file must be reviewable in roughly a quarter of the interview length. Cut rather than cram.

| Duration | Pitch length | Stories to prepare | Likely questions | Questions to ask |
|---|---|---|---|---|
| 30 min or less | 60 seconds | 2 to 3 | 5 to 6 | 2 |
| 45 to 60 min | 90 seconds | 4 to 5 | 8 to 10 | 3 to 4 |
| 90 min or more, or a panel | 2 minutes | 6 to 8, plus one deep dive | 12 to 15, grouped by topic or by panelist | 4 to 5, assigned per interviewer |

## Step 4 - Write the prep file

Use this structure. Drop sections that do not apply to the interviewer type.

1. **Snapshot** - company, role, interviewer and their type, duration, stage, and the one thing this interviewer most needs to hear. State any assumptions here.
2. **Time plan** - how the minutes are likely to be spent (intro, their questions, your questions) and what that means for answer length.
3. **Opening pitch** - a "tell me about yourself" script at the length from the table, built to lead into the top requirements. Written in first person, in the candidate's own plain wording.
4. **Likely questions and answers** - ordered by likelihood for this interviewer. For each: the question, why they would ask it, and an answer outline in bullets (situation, what I did, result, link to this role) using real material from the background files. Outlines, not memorized scripts.
5. **Story bank** - the prepared stories, each with a one-line title, the facts, the numbers, and which questions it can answer.
6. **Gaps and hard questions** - each honest gap or awkward topic (short tenure, career change, missing skill) with a truthful, short answer.
7. **Technical refresh** (technical interviews only) - topics from the job description to review, ranked by likelihood, each with the candidate's own related experience and one or two practice questions.
8. **Questions to ask** - tailored to this interviewer's role and background, not generic. Note what a good answer would tell the candidate.
9. **Five-minute review** - a short checklist to read right before the call: the pitch's first line, three points to land, names, and logistics.

## Rules

- **Truthful only.** Every claim, number and story must come from the supplied material. Never invent experience, metrics, titles or tools. If a strong answer needs a detail the files do not contain, write a clearly marked placeholder asking the candidate to fill it in.
- **Say when the fit is weak.** If a core requirement has no supporting evidence, say so plainly in the gaps section. Do not paper over it.
- **Specific over generic.** No advice that would apply to any interview ("be confident", "research the company"). Every line should depend on this interviewer, this role or this candidate.
- **Keep the candidate's voice.** Short sentences, first person, no buzzwords they would not say aloud.
- **Language.** Write in English unless the user asks for another language or says the interview is in one.
- **Lessons from past calls.** If debrief notes from earlier interviews are attached (see `prompts/call-debrief.md`), apply their lessons: stories that landed, answers to tighten, questions that caught the candidate off guard.
- **Follow-up rounds.** If notes from an earlier round are attached, build on them: what was already covered, what the previous interviewer flagged, and what this round is likely to add.

## Output

Deliver the prep file as a single document the user can keep and reread, in whatever format they ask for. In the reply, give only a short summary: the interviewer read, the top three points to land, and any gaps or assumptions the user should check.