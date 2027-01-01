---
name: visual
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Fetches the user's newest screenshots into the input folder and looks at them. Use when the user types /visual or /visual N, says "look at my last screenshot" or "check the screenshot I just took", or refers to a screenshot they just made without saying where it is.
---

# Visual input

- <purpose>
    - the user takes screenshots with a capture tool that saves them to its own folder
    - instead of copying them by hand, `/visual N` moves the N newest into the project's input folder, where the agent reads them
- <settings>
    - source folder: `SOURCE` at the top of `scripts/visual.py`, set once to the folder your capture tool saves to (subfolders included, e.g. monthly `YYYY-MM`)
    - destination: the project's input folder (the `input-folder` skill's folder): the first of `input/`, `.input/`, `_input/` at the project root that exists; `input/` when there is none; `--dest` overrides it for one run

## Procedure

1. **Read the count.**
    - `/visual 2` = the 2 newest images; `/visual` alone = 1
    - "newest" = latest modification time, across all subfolders
2. **Run the script from the project root.**
    ```bash
    python <skill-dir>/scripts/visual.py --take <N>
    ```
    - `<skill-dir>` = this skill's folder, as the skill loader names it
    - it prints one `moved <source> -> <target>` line per file, newest first
    - `--dry-run` lists without moving, for when the user only wants to know what would come
3. **Look at every moved file.**
    - open each target path printed by the script, as the `input-folder` skill describes (images: transcribe what matters, don't describe the picture)
    - use them for the current task
4. **Report in one line per file:** its new name in the input folder and what was taken from it.

## Rules

1. **The screenshot folder is reached only through the script.**
    - never list, read, open, copy or delete anything there with other tools or commands
    - this is the only exception to `fs-access-limit` rule 4 for that folder (see its rule 10)
2. **Move, never copy or delete.**
    - the files leave the screenshot folder and live on in the input folder; the user clears it
3. **Script errors are reported, not worked around.**
    - "source folder not found", "no images", "only K found": tell the user, don't look in the folder yourself

## Changelog
- 1.0.0 — first public version
