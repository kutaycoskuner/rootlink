---
name: documentation-update
version: 1.0.0
author: rootlink contributors
ai-contributors: unknown (up to 1.4.0), Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Keeps README and other user-facing docs true to the project, removing what no longer exists and documenting what is new. Use at the end of any work that changed code, folder structure, configuration or behaviour, even when the user doesn't ask for a docs update.
---

# Documentation update

- <purpose>
    - keeps documentation truthful after agentic work
    - instead of letting it silently drift from what the project actually does

## The contract

1. **Treat this as a standard closing step.**
    - after any task that changed code, file structure, config, commands or behavior
    - check whether README or other docs need updating, without waiting to be asked

2. **Find what's stale before writing anything new.** Compare the docs against the project's current state:
    - referenced files, folders or modules that were removed or renamed
    - commands, flags or config keys that no longer exist or changed behavior
    - endpoints, functions or scripts that were deleted or renamed
    - setup/install steps that no longer match the current process
    - screenshots, links or examples that no longer reflect reality

3. **Remove stale content, don't just append on top of it.**
    - docs that only grow by addition turn into misinformation
    - a section about something that no longer exists gets deleted or rewritten
        - not left in "for reference"

4. **Document what's new or changed.**
    - every new command, workflow, config option or usage pattern from the task goes into the relevant doc
    - written the way a new user needs to read it, not just a changelog bullet

5. **When removal is ambiguous, ask first.**
    - unclear whether something was deprecated on purpose or broken by accident → flag it to the user
    - don't silently delete its documentation

6. **Keep examples runnable.**
    - every command or snippet reflects the current interface
    - nothing that would fail if copy-pasted right now

7. **Match the existing doc's tone and structure.**
    - don't restructure a whole README unless asked
    - update in place, keeping its formatting conventions

8. **Put it where its reader looks.** Follow the project's existing doc layout; don't invent a new one.
    - one project, one README
        - `README.md` holds only what someone on a new machine needs for a first successful run
            - prerequisites, install, quick start
            - around 150 lines at most
        - if there's a docs folder (e.g. `documentation/` with `usage/`, `development/` ...), everything else goes there
            - each file listed in that folder's index
    - a collection of self-contained tools (one folder per tool)
        - each tool's own `README.md` is its doc: what it does, setup, example commands, config/.env keys
        - a root README only lists the tools, one line each, with links
    - in every layout, module docstrings (`code-file-header`) say how one file works and what it needs
        - docs link there instead of repeating it
    - moving content out of a README
        - when a section grows past ~40 lines or only matters to developers (verification results, history, internals) and a docs folder exists
        - move it to the matching file, leave a one-line link behind, add the file to the index
        - fix its relative links and every "see below/above" that now points into a different file
    - tables of contents (a docs index, a README's documentation section)
        - indented lists of links, not tables
        - area → file with a short description → the file's sections (as `#anchor` links)
    - <local notes in a docs folder>
        - a file or folder whose name starts with `_` inside a docs folder (e.g. `docs/_deploy.md`) is the user's local note, kept out of git by that folder's `.gitignore` (`_*`)
        - never link it from a README, a docs index or any published doc: the link would be broken for everyone else
        - when such a link is found, remove it; say so in the reply
        - the rule covers files inside the docs folder only; root folders like `_display/` that are committed stay linkable

9. **Never edit the user's personal notes.**
    - process logs, notebooks, changelogs and time logs the user keeps for themselves are not user-facing docs
    - anything in `_documentation/` outside `ai-workflows-shared/` and `ai-workflows-private/` is read-only for AI (`fs-access-limit` rule 8)
        - even when asked to update the docs
    - if something there looks stale, show the proposed text in chat and let the user apply it

10. **Log content changes in the file itself.**
    - every file in a docs folder ends with a change-log section
        - heading in the doc's own language (`## Changes` in English docs)
        - one line per content change, newest first: `- YYYY-MM-DD — what changed (and why, if not obvious)`
        - so a reader can tell how current a page's status statements are without leaving it
    - log changes to facts, behaviour, status or structure, not typo or link-only fixes
    - content moved between files is logged in both ("taken over from X" / "moved to Y", in the doc's language)
    - a new file starts with its first entry
    - `README.md` files get no log: they're short entry points, and git history covers them

11. **README layout and setup instructions.** Follow the project's README template if it has one (e.g. `_template/README.md`); otherwise:
    - top: everything centered
        - `<h1 align="center">` title
        - a centered description below it: `<h3>` for a one-line tagline, `<p>` for one or two sentences; keep whichever the README already uses
        - badges in a `<p align="right">` block below the description, right-aligned (the title, description and header image stay centered)
            - e.g. Python version, template version, last commit to the folder via `?path=<folder>`
        - example
            ```html
            <h1 align="center">
                Project Name
            </h1>

            <p align="center">
                One or two sentences: what it does and when you'd use it.
            </p>

            <p align="right">
                <img alt="Last Update" src="https://img.shields.io/github/last-commit/<owner>/<repo>" />
            </p>
            ```
        - optional header image (a screenshot, an architecture graph): its own centered block **below the badges**
            - the image, then `<br>`, then a one-line caption in `<sub><i>…</i></sub>`
            - `alt` describes what the image shows in a sentence, for screen readers and broken images
            - images live in a committed folder at the root (e.g. `display/`), named `<YYYYMMDD>-<name>_v<n>.<ext>` (or the project's existing scheme, e.g. `<version>-<name>.png`); a drawn graph keeps its editable source next to it under the same name (e.g. `graphs/<YYYYMMDD>-<name>_v<n>.json`), linked from the caption
            - example
                ```html
                <p align="center">
                    <img alt="What the image shows, in one sentence" src="display/20261101-architecture_v1.svg" />
                    <br>
                    <sub><i>One-line caption; source: <a href="graphs/20261101-architecture_v1.json">graphs/20261101-architecture_v1.json</a></i></sub>
                </p>
                ```
    - sections separated by a full-width divider line (90 dashes)
        - typical order: `Folders` (commented tree), `Usage`, `Settings`, `Setup Python Environment`
    - prerequisites are their own bulleted list, outside the code block
        - each with a bold name and an install link: `- **Python 3.10+**: [Install Python](...)`
    - installation is **one** code block, not a numbered list of small blocks
        - steps split by comments, numbered when there are several: `# 1. Clone the repository`
        - OS variants as indented comment labels under the step (`#   Windows:` / `#   macOS / Linux:`)
        - ends with how to run it, and the optional deactivate
    - example
        ```bash
        # 1. Go to the tool's folder
        cd <repo>/<tool>

        # 2. Create a virtual environment
        python -m venv .venv

        # 3. Activate it
        #   Windows:
        .venv\Scripts\activate
        #   macOS / Linux:
        source .venv/bin/activate
        ```

12. **Guides: what and why first, general steps, the project's own setup as an example, no filler.**
    - every tool or service a guide introduces gets a short "what it is and why we use it" section before the steps
        - one bullet per tool: what it is in one line, `why:` in one line
    - steps are written for the general case (any machine, OS or provider the guide can apply to)
        - where this project's setup differs, add an `> **Example: <setup>**` block under the step
    - personal or confidential values appear only as placeholders, listed in a table at the top (see the project's secrets doc, if any)
    - concise: one fact per bullet, no intros, recaps or repeated explanations; link instead of repeating another page

13. **Design choices: why, not only how.**
    - every choice a reader could question ("why not just …?") gets a short `Why` part next to the how
        - typical: an extra build step, a cache, a format, a library picked or skipped, splitting something up
    - what it holds
        - the problem the choice solves, with this project's numbers (sizes, times, memory, limits), not general claims
        - the simpler alternative and what it would cost, side by side (a table works well)
        - what the choice costs (time, files, complexity)
        - when the simpler alternative is good enough
        - what the choice makes possible later, if that's part of the reason
    - written when the choice is made, not later: a question from the user about "why" is a sign the doc missed it
    - kept short: one table or a few bullets; the reasoning, not a tutorial on the technique

14. **After a change of structure: the walk test.**
    - when: folders were added, moved, renamed or split, or an entry file (`AGENTS.md`, a docs index, a root README) changed
    - walk the project as an agent or person with no memory of it, using only the files
        - where am I, and where do I go for a typical task? answered by the entry file and at most two more files
        - what is done, and what comes next? visible on disk, not only in the chat
        - does every path and link named on the way exist?
        - is a fact written in two places? keep one, link from the other
        - does the entry file hold details instead of pointing to them? move them out
    - a step fails: fix the structure or the pointer, don't add an explanation of how to read it
    - something in `_documentation/` has to change for it: propose the lines (rule 9)

## What this skill does NOT cover

- writing full documentation from scratch for a legacy, undocumented project
    - a larger task; ask the user first
- auto-generating changelogs or release notes as a separate artifact, unless the project already keeps one
- API reference generation from docstrings/comments (separate concern)

## Quick self-check after any agentic work

- [ ] Did anything I changed get referenced in README or other docs?
- [ ] Are there doc sections describing something that no longer exists?
- [ ] Do the documented commands/examples still work as written?
- [ ] Is anything new I added actually explained anywhere?
- [ ] Am I unsure if a removal was intentional? → ask, don't delete silently.
- [ ] Is each README still a short entry point, with details where the project's layout puts them and all links working?
- [ ] Did every docs-folder file whose content I changed get a dated change-log line?
- [ ] Is every table of contents an indented list of links?
- [ ] Does any README or published doc link to a "_"-prefixed file in a docs folder? → remove the link
- [ ] Are prerequisites a separate list and installation one commented code block?
- [ ] Does each guide say what its tools are and why, keep the project's setup in example blocks, and avoid filler?
- [ ] Does every design choice a reader could question have its why: the problem with numbers, the simpler alternative and its cost, when the alternative is enough?
- [ ] Did I leave `_documentation/` (outside `ai-workflows-shared/` and `ai-workflows-private/`) untouched, proposing text instead?

## Changelog
- 1.0.0 — first public version
