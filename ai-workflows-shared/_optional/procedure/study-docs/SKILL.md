---
name: study-docs
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: How a learning process is documented in docs/, one page per topic, updated after every finished step. Use when the user is learning something in a repository and wants notes, a learning log, a tutorial page or an install guide, or a study-mode step is finished.
---

# Study docs

- <purpose>
    - the repo keeps a readable record of what was learned, in order, so it can be re-done on another machine or revisited later
    - the agent writes it; the user's own notes (`_documentation/`) stay theirs
- builds on `documentation-update` (README layout, TOC as link lists, `## Changes` log); this skill adds the learning-specific layout

## Layout

1. **One page per topic in `docs/`.**
    - name: `<NN>-<topic>.md`, e.g. `01-install.md`, `02-cargo.md`; `NN` is the learning order
    - a topic too big for one page gets a folder `docs/<NN>-<topic>/` with its own pages, same naming
    - exercise and project code lives in the repo's code folders, not in `docs/`; pages link to it
2. **README TOC grouped by phase.**
    - phases are the learning path, e.g. Install → Concepts → Practice → Projects
    - indented list of links: phase → page with a short description → its sections as `#anchor` links
    - a page is added to the TOC in the same write that creates it
3. **Page layout, in this order.**
    - `# <NN> <Topic>` title, one-line purpose under it
    - `## What & why`: one bullet per tool or concept: what it is in one line, `why:` in one line
    - `## Steps`: numbered, a **bold one-line lead** each, then the command, then `expect:` with the output to look for
    - `## Lessons`: one line per general rule learned, e.g. "cargo builds; rustc is rarely called directly"
    - `## Problems`: only real ones met, as `error` → `cause` → `fix`
    - `## Changes`: per `documentation-update` rule 10
    - empty sections are left out, not filled with placeholders

## Platforms

1. **Every setup or install step covers Windows, macOS and Linux.**
    - the same command for all: written once, no labels
    - different commands: one labeled bullet per OS, each with its own code block
        ````markdown
        - <windows>
            ```powershell
            winget install <package>
            ```
        - <macos>
            ```bash
            brew install <package>
            ```
        - <linux>
            ```bash
            sudo apt install <package>    # Debian/Ubuntu
            ```
        ````
    - Linux: Debian/Ubuntu first; other distros as an extra line only when commonly needed
    - prerequisites that differ per OS (compilers, linkers, build tools) go in the same labeled bullets
2. **The user's own machine as an example.**
    - where the user's setup adds something (shell, editor, path), add an `> **Example: <setup>**` block under the step
    - no personal values (user names, paths with names, tokens); use placeholders

## Procedure

1. **Update after each finished step.**
    - in study mode: once the user ran the step and the result is understood, propose the page update with the next write batch
    - write what actually happened (real output, real errors), not what was planned
2. **Facts are checked, not remembered.**
    - versions, URLs, commands: verified from official sources or the user's own output
3. **Style.**
    - nested `-` bullets, 4-space indents, one fact per bullet, short phrases
    - no intros, recaps or prose paragraphs; link instead of repeating
4. **Writes follow `fs-access-limit`.**
    - docs/ and README are in the working folder: batch approval

## Changelog
- 1.0.0 — first public version
