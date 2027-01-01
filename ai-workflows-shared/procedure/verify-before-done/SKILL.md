---
name: verify-before-done
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Proves that a change works before the agent calls it done, with one really run check per requirement. Use before saying that a change to code, a script, a config or a build is finished, when the user asks to verify or prove something, or when test commands change. Not for questions, notes or text edits.
---

# Verify before done

- <purpose>
    - "done" means someone saw it work, not that the code looks right
    - the user can see what was checked, what wasn't, and repeat the checks
    - the commands for a project are found out once and written down, not guessed again in every session

## Procedure

1. **Read the project's verification page.**
    - `docs/verification.md`, or the place where the project keeps its docs
    - no page: find the commands in the README, manifests and test config; see "The verification page"
    - never invent a command; one that isn't documented or seen in the project is a guess, so say so
2. **List the requirements before testing.**
    - one line per thing the user asked for: what should be seen, and which check shows it
    - add what the change could break: one failure case, and what worked before
    - match the effort to the change: a one-line fix may need one check
3. **Run the checks, cheapest first.**
    - syntax and static checks, then tests, then the real thing the way its user would use it
    - reading the code is not a check
    - use test data or a copy; never test on real data that can't be restored, or on a live system
    - a check that writes, installs or costs something follows the project's safety rules first
4. **Handle failures honestly.**
    - caused by the change: fix it, then run that check and the ones it could affect again
    - there before the change: report it separately, don't fix it unasked
        - to tell which: run the check on the old version if that is possible without touching the user's work; otherwise say it is unclear
    - never weaken, skip or delete a check so that it passes
5. **Clean up what you started.**
    - stop the servers and processes you started, and only those
    - remove only the temporary files you created
6. **Report.**
    - lead with whether it works
    - several checks: a table; one or two: a sentence is enough

        | Requirement | Check | Result | Evidence |
        |---|---|---|---|
        | what was asked | command or action | pass / fail / not run | what was seen |

    - `not run`: anything skipped, blocked or impossible here; never count it as a pass
        - give the user the exact steps to check it (see `explain-commands`)

## The verification page

- one short page per project, for people and agents
- what it holds, each only if the project has it
    - setup: what must be installed or running first
    - checks: command, where to run it, what a good result looks like
    - test data: where it is, and what must never be used for testing
    - manual checks: steps only a person can do (a device, a game client, a visual check)
    - known failures: checks that fail already, with the date and the reason
- <creating or changing it>
    - missing, and the project has checks worth repeating: propose the text once, and write it only after the user's yes
    - only commands that were run and seen to work; mark the others `not tried`
    - no secrets or personal paths
    - a command changed: update the page in the same task (see `documentation-update`)
    - no empty headings or placeholders to fill in later

## Related

- `agent-squad`: its planner and tester use the same page
- `clean-main-entrypoint`: the before/after comparison for changes that must not alter behaviour

## Quick self-check

- [ ] Does every requirement have a check that was really run, or a clear `not run`?
- [ ] Did I run the thing itself, not only read it or check its syntax?
- [ ] Are failures from before the change listed separately?
- [ ] Did I stop only what I started?

## Changelog
- 1.0.0 — first public version
