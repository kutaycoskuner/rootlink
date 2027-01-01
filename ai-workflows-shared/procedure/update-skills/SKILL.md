---
name: update-skills
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: The /update-skills command, which checks the skill links, hands the user the linker command and re-reads the safety rules. Use when the user types /update-skills, asks to refresh or re-link skills, or says a new or changed skill isn't picked up.
---

# Update skills

- <purpose>
    - one command brings the agent's skill folders in line with the master trees and puts the rules that matter most back in front of the agent
    - the agent finds what's out of date and hands over the one command that fixes it; the user runs it, because only the user makes symlinks
    - the safeguards and the prompt log are re-read, not remembered, so a long session doesn't drift from them

## The procedure

1. **Log the prompt first.**
    - `/update-skills` with words of its own is a prompt: log it per `process-log` before anything else
    - a bare `/update-skills` is logged too: it stands on its own

2. **Dry run the linker and show the result.**
    - from the project root (where `_documentation/` is)
        ```powershell
        python _documentation/ai-workflows-shared/_scripts/link_skills.py update --dry-run
        ```
    - report only the lines that aren't `[OK]`: `WOULD LINK`, `WOULD REMOVE`, `OVERRIDE`, `SKIP`, errors
    - nothing to change: say so and go to step 4
    - a `SKIP` (a real file or a hand-made link in a target folder) or an error: stop and show it; the user decides (e.g. `clean` instead of `update`)

3. **Hand the user the update command.**
    - the update creates symlinks, and `fs-access-limit` lets only the user do that: the agent never runs it, not even here
        ```powershell
        python _documentation/ai-workflows-shared/_scripts/link_skills.py update
        ```
    - give it per `explain-commands`: run from the project root, in any terminal, and what to expect (the same lines as the dry run, `LINKED` instead of `WOULD LINK`)
    - only `update`, never `clean`, unless the user asks for `clean` by name
    - the user says it's done: run the dry run again, it should list only `[OK]`; anything else, show it
    - a failure (e.g. no symlink rights on Windows: Developer Mode or an admin terminal): explain the error, don't suggest a way around it

4. **Re-read the rules in force.**
    - read the files themselves, not from memory
        - every skill in `_documentation/ai-workflows-shared/safeguards/`
        - `process-log`
        - every skill in `_documentation/ai-workflows-private/`
    - skills newly linked by the user's update: read their frontmatter `description`, so they trigger when they should

5. **Confirm them in a few lines.**
    - one line per skill from step 4: its name, version and the rule it holds the agent to, in the agent's own words
        - e.g. `fs-access-limit 5.2.0: writes in the project only from a numbered list you approve`
    - name anything the agent did against them earlier in the session, plainly, and what changes from now on
    - no full skill text, no list of skills that were already linked and unchanged

## Changelog
- 1.0.0 — first public version
