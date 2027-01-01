---
name: task-report
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Writes a short report of finished work for a task tracker, in the team's language with an English copy. Use when the user asks for a task, ticket or tracker report, a summary for the team, or "write it for ClickUp/Jira/Trello".
---

# Task report for a task tracker

- <purpose>
    - the team reads finished work in their task tracker, not in the code or the chat
    - a short report with the reasons lets them follow decisions without asking
    - the user pastes it; the agent only writes the files

## The procedure

1. **Collect the facts from the record, not from memory.**
    - what was done: the project's changelog entries and `git log` for the period, the docs that changed
    - why: the user's own words in this request and in the prompt log or progress notes
    - priorities: the team's current priority list, if the project keeps one (e.g. a tasks or priorities file)
    - limitations: open points the user named, untested parts, known risks
    - unclear what the period or the topic is: ask before writing

2. **Write for the reader, not for the developer.**
    - the reader is the team (often non-developers), not the user
    - name results and effects, not internals
        - yes: "builds keep running when the interface is closed"
        - no: tool names, file paths, commands, version numbers, class or function names
        - one exception: something the reader must type or open themselves (e.g. a start command)
    - one fact per bullet; short sentences; no paragraphs

3. **Use this structure, with the headings in the report's language.**
    - `#` title: the topic in a few words
    - **Goal:** one line, who can now do what
    - **Priority:** why this came first (whose priorities, which date), what waits because of it
    - `## What is done`
        - each item: a **bold short lead**, one sentence what it does
        - under it: `- Why: …` in one sentence
        - the most important items first
    - `## Limitations`
        - what doesn't work yet, what is planned, what may break, each with what happens next
    - optional `## Next steps`, only if the user named them

4. **Write two files into the temp folder.**
    - the team's language (the language of the tracker's other tasks) and a copy in the user's language, if that is another one
    - folder: the project's temp folder (e.g. `.temp/`), never the docs or the tracker itself
    - names: `_<YYYYMMDD>-<tracker>-<topic>-<lang>.md`, e.g. `_20261119-jira-server-builds-de.md` and `...-en.md`
        - the leading `_` keeps it out of git where the project ignores such files
    - both files say the same; the copy is a translation, not a summary

5. **Hand it over.**
    - one line naming the audience as understood (e.g. "Written for: the team in Jira")
    - the two file paths and a one-line outline of what's in it
    - say what was left out on purpose (technical details), so the user can ask for it
    - the user copies it into the tracker; the agent never posts it

## Rules

1. **Short beats complete.** One screen per language; drop what the reader can't act on.
2. **Every "done" point has its "why".** A point without a reason is cut or asked about.
3. **No secrets or personal data.** No passwords, tokens, IP addresses, server user names or e-mail addresses, even if they appear in the notes.
4. **Facts only.** Nothing that wasn't done or decided; planned things go under limitations or next steps, marked as planned.

## Changelog
- 1.0.0 — first public version
