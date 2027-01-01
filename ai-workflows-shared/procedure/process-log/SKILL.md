---
name: process-log
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Keeps the record of the user's prompts, word for word and with the time, in _documentation/prompts/. Use at the start of every reply in a project that has a _documentation/ folder, and when the user says a prompt is missing or asks to log the conversation.
---

# Prompt log

- <purpose>
    - the user wants every prompt of every session on record: what they asked, in their own words, when, and which AI model they asked
    - the agent keeps that record in its own monthly file, so the user's hand-written progress logs stay entirely theirs

## Where the log is

1. **One file per month in `_documentation/prompts/`.**
    - named `<YYYYMM>-prompts.md`, e.g. `202610-prompts.md` for October 2026
    - the first prompt of a new month creates the next month's file; earlier months are never touched again
    - other files in `prompts/` (e.g. the user's older `YYYYMMDD-<topic>.md` notes) are not the log: leave them alone
2. **The user's logs are off limits.**
    - `_documentation/progress/` and `_documentation/process/` are the user's own; the agent never writes there, not even a prompt or a time mark
    - reading them for context is fine
3. **Allowed without asking, within strict limits.**
    - `fs-access-limit` rule 8 lets the agent create and append to `prompts/<YYYYMM>-prompts.md` without a go-ahead
    - only what this skill describes: day lines, the user's prompts with a time mark, and the agent's `< ` summary lines
    - in a project whose filesystem rules don't have that exception: don't write; show the lines to add instead

## The file's structure

- day line: `- [YYYYMMDD-<model id>]` at column 0, e.g. `- [20261012-claude-opus-5-5]`
    - `<model id>`: the exact model ID of the AI answering in this session, as given in its environment (not a guess)
    - the model changes during a day (new session, other model): a new day line with the same date and the new model ID; following prompts go under it
- prompt: `    - <prompt text> [HH.MM]` (4 spaces), under the current day line
    - `[HH.MM]`: local time the prompt was received, 24 h (e.g. `[12.06]`)
        - time unknown (e.g. a prompt logged late): `[xx.xx]`, never a guessed time
    - multi-line prompts keep their line breaks; continuation lines are indented 6 spaces, to the text; the time mark goes at the end of the last line
- agent summary: `        - < <summary>` (8 spaces), directly under the prompt the reply answers
    - one line in the agent's own words, e.g. `        - < asked: shared or private skill for the exporter?`
    - `<` marks it as the agent's, so it is never mistaken for the user's words
    - no time mark
- nothing else: no blank lines between prompts, no headings, no full agent answers

## Procedure

0. **Log only prompts that stand on their own.**
    - a message that only answers a question or approves a step -- "yes", "1-6", "a", "done", "do it", "ok" -- means nothing without the question before it: don't log it
    - a message that says what to do, asks something, or explains why, in its own words, gets logged (even if it also answers a question)
1. **Log first, in every reply.**
    - before anything else the reply does, append the prompt just received
    - mid-turn messages count as prompts too; each one gets its own bullet
2. **Write it exactly.**
    - the prompt word for word, typos included -- it is the user's record, not a summary
    - pasted content (logs, errors, code) is part of the prompt and is logged word for word too
    - attachments that aren't text (screenshots): note them in brackets, e.g. `[image]`
3. **Day line and file.**
    - the file for this month doesn't exist: create it, starting with today's day line
    - the last day line is not today's date with this model: add a new day line first
    - append at the end of the file; keep its line endings (e.g. CRLF on Windows) and UTF-8 encoding
4. **Summarize context-clear questions and proposals, at the end of the reply.**
    - same test as step 0: log it only if the summary makes sense read on its own later
        - yes: a question or proposal with its subject, e.g. "asked: keep old exporter in legacy/ or delete?", "proposed `< ` summary lines in the prompt log"
        - no: routine status, "done", tool output, file lists, small check-ins like "shall I continue?"
    - written last, after the reply's work, so it states what was actually asked or proposed
    - a prompt that wasn't logged (step 0): its reply's summary goes under the last logged prompt
5. **Never touch anything else.**
    - no edits to existing lines, no reordering, no reformatting, no fixing typos, no full answers, other summaries or headings
    - a prompt that is already logged (the user re-sent it, or a retry): don't log it twice
6. **Say nothing about it unless asked.**
    - the log is routine; no "logged your prompt" line in the reply
    - if writing fails, say so in one line

## Changelog
- 1.0.0 — first public version
