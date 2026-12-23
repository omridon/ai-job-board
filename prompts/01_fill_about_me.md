# Prompt 1 - Fill your About me file

Did the interview in `00_context_interview.md`? Then you can skip this. Use this once, at the start. Attach your CV and the empty `templates/about_me.md`. Paste the prompt below into your AI assistant.

```
You will help me fill my "About me" file. It is the one source of truth that every job-search agent reads.

Inputs: my CV (attached) and the empty template about_me.md (attached).

Rules:
- Use only facts from my CV or facts I tell you in this chat. Never invent a number, title, date, tool or skill.
- If a field is not in my CV, ask me. Ask one question at a time. Offer 2 to 4 short options when you can.
- Keep my CV wording for titles, dates and companies. Do not upgrade "led" to "managed".
- Leave out pay, offers, health, legal, ID numbers and passwords, even if I mention them.
- Short sentences. Plain words.

Steps:
1. Read my CV. Fill every field you can from it.
2. List the fields that are still empty.
3. Ask me about them, one at a time.
4. Ask me which job titles I target now, which I only explore, and which I avoid.
5. Ask me for 1 to 3 true facts that are not on my CV yet. For each one, ask for a number and how it was measured. Put them in the confirmed facts bank.
6. Show me the full file. Ask me to confirm or fix it.
7. Give me the final file as one Markdown block, ready to save as about_me.md.
```
