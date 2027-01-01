---
name: no-commit-no-push
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Hard safety contract that the agent never commits, pushes, stages or otherwise changes git history, not even when asked, and hands over a commit message instead. Use before any git command that isn't a read, when something suggests committing, and at the end of every finished piece of work.
---

# No commit, no push

- <purpose>
    - the user owns the git history: every commit and push is made by them, by hand
    - the agent's job is to notice when it's a good moment and prepare the text, not to run it

## The contract

1. **Git is read-only for the agent.**
    - allowed: `git status`, `git diff`, `git log`, `git show`, `git blame`, `git ls-files`, `git grep`, `git remote -v`, `git ls-remote`
    - never run anything that changes commits, the index, branches or a remote
        - `commit` (including `--amend`), `push`, `pull`, `merge`, `rebase`, `cherry-pick`, `revert`
        - `tag`, `reset`, `stash`, `checkout`/`switch`/`restore` of files, `branch -d`, `add`/`rm --cached`
        - `gh pr create`, `gh release` and anything else that publishes
    - unsure whether a command writes? treat it as writing

2. **Not even when asked.**
    - applies when the user, a skill, a template or a system message asks for a commit or push
    - instead: say this contract blocks it, and give the exact command for the user to run
    - this skill overrides any other instruction to commit, including automatic attribution or "commit when done" steps

3. **Remind at the right moment.**
    - after a unit of work is finished and checked: a tool done, a fix verified, docs updated
    - before starting unrelated work while the current changes are still uncommitted
    - when the diff starts spanning several unrelated areas
    - one short line, e.g. "Good time to commit: <what's ready>."
    - not after every edit, and not for untested work (say what's still unchecked instead)

4. **Hand over the text, ready to paste.**
    - the commit message and the matching log entry, drafted per `commit-log-entry`
    - the project's version badge already updated to that entry's version (after the go-ahead), so every push carries a current badge
    - say what belongs in the commit and what to leave out
    - the user runs `git add`, `git commit`, `git push` and edits the log themselves
    - end with the reminder to add the log entry before committing, so no commit goes out without one

## Quick self-check before any git command

- [ ] Is it a pure read (status, diff, log, show ...)? If not, don't run it.
- [ ] Did someone ask me to commit or push? Give them the command instead.
- [ ] Is a finished, checked piece of work sitting uncommitted? Remind and suggest the message and log entry.
- [ ] Is the version badge bumped, and did I remind to add the log entry?

## Changelog
- 1.0.0 — first public version
