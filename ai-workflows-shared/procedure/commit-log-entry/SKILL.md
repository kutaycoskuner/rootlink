---
name: commit-log-entry
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: How to suggest a commit message and the matching entry for the user's hand-written changelog. Use when the user approves finished changes, asks for a commit message, a log entry or what changed, says it is time to commit or push, or wants missing entries filled in. Never unprompted.
---

# Commit and log entry

- <purpose>
    - every commit has exactly one log entry, so the log reads like the git history with the reasons added
    - the user writes the log and makes the commits; the agent drafts both, in the log's own format

## When to draft

- only after the user has reviewed and approved the changes, or asked for a commit message or log entry
- finished work without that approval: list the changed files (one line each, what changed) for the user to review, and stop there
    - no commit message, log entry or badge bump in that reply
    - the user checks the changes first; an early entry goes stale with every correction they ask for
- the user asks for corrections instead: make them, list again, wait again

## Before drafting

1. **Read the log first, every time.** Find the project's changelog (e.g. `_documentation/log.md`) and take from it
    - re-read it right before each draft, never reuse a version from earlier in the session: the user may have pasted an entry since
    - an entry already in the log keeps its version, committed or not; the next entry increments from the newest one there
    - the entry format of the most recent entries (newer entries win if the format changed over time)
    - the version of the newest entry
    - the action keys (e.g. a `# Keys` section: `add`, `fun`, `ref`, `fix`, `del`, `set`, `ins`, `org`, `arch` ...)
    - the log's own procedure, if it has one (e.g. "update version and date", "add desc to readme")
2. **Read git.**
    - `git status --short` and `git diff --stat`: what this commit will contain
    - `git log --format='%h %cs %s'` since the newest logged commit: anything pushed but not logged
3. **Check what's in the commit.**
    - group the changes by tool or area
    - name what doesn't belong (unrelated untracked folders, personal files) so the user can leave it out
    - if the work is untested, say so before suggesting the commit

## The commit message

- one line, lowercase, in the style of the project's recent commits
    - e.g. `revision and standardization: <tool>`, `add <tool>`, `fix <what>`, `update <tool>; <second change>`
- names the tool or area first-class, so `git log` alone tells what moved
- no attribution lines unless the user's settings ask for them

## The log entry

- one entry per commit, newest at the top, placed directly above the previous newest entry
- format: copy the newest entry's shape exactly, e.g.
    ```markdown
    - [0.28.0]<add revision and standardization: <tool>>
        - 20261004
            - fun <tool> <what it does now>
            - add <tool> <new files, options or examples>
            - del <tool> <removed things>
            - ins README: <docs that changed>
    ```
    - title: the key that fits the whole commit, then the commit message
    - date: the commit day as `YYYYMMDD`; a commit spanning days still gets one entry, under its commit date
    - lines: `<key> <tool> <change>`, one fact each, using only keys from the log's Keys section
- version
    - always semantic versioning with three parts, `<MAJOR.MINOR.PATCH>`, also when the last part is 0: `0.28.0`, never `0.28`
        - older entries with two parts stay as they are; read `0.27` as `0.27.0` when counting on
    - major (`0.28.1` -> `1.0.0`): only when the user says so
    - minor (`0.27.0` -> `0.28.0`): a new tool, a tool migrated or reworked, a new feature
    - patch (`0.28.0` -> `0.28.1`): a follow-up or fix to the previous entry's work
    - never reuse or skip a version; follow the log's newest entry, not memory
    - several uncommitted entries (e.g. one pasted earlier, one drafted now): suggest one commit per entry, and say which files go in which

## The version badge

- the project's version badge (e.g. `Version-0.38.0` in the root README) always shows the version of the newest log entry
- update it yourself whenever you prepare a commit, to the version of the entry you draft
    - every commit, not only big ones: a push must never leave the badge behind the log
    - it's a file write, so it still needs the user's go-ahead (`fs-access-limit`); ask as part of the handover, don't leave it to a reminder
- put the badge in the same commit as the entry it matches, and add an `ins` line for it to the entry
- the README's other dates and descriptions for what changed (e.g. a tool's "Last update") belong in the same commit
- <every place that shows the version>
    - not only the badge: find every place the project shows its version and bring each to the entry's version in the same commit
        - the package manifest (e.g. `package.json` `version`, `pyproject.toml`), which often feeds an app's version line or footer
        - a version shown on a page or in a UI (e.g. a footer "v<version> · last update <date time>" built from the manifest and the build time)
    - a page that is published from built output (e.g. a static site built into `docs/` for GitHub Pages) shows the new version only after a rebuild: rebuild it and include the output in the commit
    - check the built output, not only the source: search it for the new version string and today's build date
    - a separate log for a separate part (e.g. `log-<part>.md` for a linked repository) has its own versions; its manifest follows that log, not the main one

## Back-filling missing entries

- list the commits pushed after the newest logged one
- write one entry per commit, oldest gets the lowest version, all inserted newest first
- describe each from `git show --stat <hash>` and the files' content at that commit (`git show <hash>:<path>`), not from memory of the session
- a commit whose message is vague gets a precise title from its content, keeping the original message in it

## Who writes what

- the agent drafts the commit message and the entry in chat, ready to paste
- if the log lives in a folder that is read-only for agents (`fs-access-limit`), never edit it; say where the entry goes instead
- every handover ends with an explicit reminder to add the entry to the log before committing, naming the log file and where in it the entry goes
    - e.g. "Add the entry to `_documentation/log.md` above `[0.37.0]`, then commit."
    - also when the user only asked for a commit message: a commit without its log entry is the gap this skill exists to prevent
- the user runs the commit and push; the agent never commits or pushes, not even when asked (see `no-commit-no-push`)

## Quick self-check

- [ ] Did the user approve the changes or ask for the text? If not, list the changes for review instead.
- [ ] Did I re-read the log just now, and is my version one above its newest entry (committed or not)?
- [ ] Is there one entry per commit, including back-filled ones?
- [ ] Does every line use a key from the log's Keys section?
- [ ] Did I name what to leave out of the commit?
- [ ] Is the version badge updated to this entry's version, in this commit?
- [ ] Do the manifest and every displayed version (page footer, UI version line) show this version, and is published built output rebuilt (checked in the output itself)?
- [ ] Did I end with the reminder to add the entry to the log?

## Changelog
- 1.0.0 — first public version
