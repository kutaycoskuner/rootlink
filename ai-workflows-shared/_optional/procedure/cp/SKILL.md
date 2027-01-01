---
name: cp
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: The /cp command. The user writes the next prompt into their own progress log and the agent reads the newest one there and carries on with it. Use when the user types /cp, says "read my latest prompt", "check my progress log" or "continue from my notes".
---

# Copy-paste prompt (`/cp`)

- <purpose>
    - the user keeps their own progress log while working and writes their next prompt there, in context, instead of retyping it in the chat
    - `/cp` hands that prompt to the agent: read it from the log, treat it as if it had been typed, continue the work

## The procedure

1. **Find the log.**
    - the newest file (latest modification time) in `_documentation/progress/`, or `_documentation/process/` where the project uses that name
    - only files directly in the folder; subfolders like `old/` are archives
    - not found: say so and stop; don't look anywhere else

2. **Read it whole.**
    - read-only: the log is the user's own (`fs-access-limit` rule 8, `process-log`); nothing is ever added, ticked or fixed in it
    - its shape, as the user writes it
        - `- [YYYYMMDD]` day lines
        - `- <topic>` lines: the subject the following entries belong to
        - `- > <text>` lines: prompts meant for the agent, word for word
        - other bullets: the user's own notes, results, decisions, `[push]<commit message>` markers
    - the topic and the notes before the prompt are its context: what was decided, what's done, what the user is aiming at

3. **Pick the new prompt.**
    - the `> ` lines at the end of the file, newest last
    - new = not yet in the agent's prompt log (`_documentation/prompts/<YYYYMM>-prompts.md`), compared by text
        - several new ones: take them in order, oldest first, as one request; say which ones were taken
        - none new: say that the latest `> ` prompt was already handled, quote it, and ask what to do; don't redo it
    - a prompt that looks unfinished (cut off mid-sentence, a few words with no verb, e.g. "on the next level"): quote it and ask what was meant, instead of guessing
    - no `> ` lines at all: take the last bullet under the newest topic, quote it, and ask whether that is the prompt

4. **Log it, then act on it.**
    - log the picked prompt word for word per `process-log`, as if it had been typed in the chat
        - the `/cp` command itself is not logged separately: the prompt it carries is the input
    - carry on exactly as for a typed prompt: every other skill applies (write approvals, `documentation-update` ...)
    - start the reply with one line naming what was taken, e.g. `From progress/20261105-map.md, <styling the map>: "…"`

## Rules

1. **The log is never written.** No ticks, no "done" marks, no answers in it; the agent's record is the prompt log.
2. **Only the newest file.** Older progress files are context the user can point to; they never supply the prompt.
3. **Quote, don't paraphrase,** when asking about an unclear or already handled prompt, so the user sees exactly what was read.

## Changelog
- 1.0.0 — first public version
