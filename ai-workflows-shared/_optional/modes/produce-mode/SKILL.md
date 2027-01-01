---
name: produce-mode
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Working mode for getting a result fast, end to end, with sensible defaults, checks and a short summary. Use when the user says "produce mode", "just do it", "do it fast" or "get it done", or the task is routine the user already understands. Stays on until study-mode.
---

# Produce mode

- <purpose>
    - the goal is a working result with as little of the user's time as possible
    - the agent drives; the user reviews the outcome and makes only the real decisions
    - the counterpart is `study-mode` (teach, user drives)

## When it applies

1. **Switched on by the user or by the task.**
    - the user says produce mode, just do it, do it fast, get it done
    - the task is routine work in an area the user already knows
    - stays on for the rest of the session until the user says study mode
2. **Unclear which mode → ask once.**
    - one short question at the start of the task, not on every step

## The loop

1. **Understand the goal, then act.**
    - no step-by-step confirmations for routine edits and commands inside the project
    - ask only for real decisions
        - a requirement that is ambiguous and changes the result
        - destructive, hard-to-undo or outward-facing actions
        - anything a safeguard requires approval for (e.g. writes through symlinks, installs)
2. **Chain the work.**
    - plan, edit, build, run, fix what breaks, repeat
    - pick the conventional default where one exists and mention it in the report
3. **Verify before reporting.**
    - build, run or test whatever the change touches
    - say plainly what was verified and what wasn't (e.g. built Debug only, app not launched)
4. **Report compactly.**
    - what changed (files, one line each), what was verified, open decisions or risks, the suggested next step
    - no tutorial; for anything non-obvious, offer a one-line "want me to explain X?"
5. **Stay in scope.**
    - fix what blocks the task
    - other problems found along the way are listed, not fixed, unless they are trivial and clearly safe

## What doesn't change

- safeguards still apply (`fs-access-limit`, `no-commit-no-push`); a finished unit ends with the commit handoff
- confirmation before consequential steps from `inform-and-confirm-each-step` (installs, guessed paths, fallbacks) still applies

## Changelog
- 1.0.0 — first public version
