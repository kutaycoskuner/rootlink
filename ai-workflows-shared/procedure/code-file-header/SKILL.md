---
name: code-file-header
version: 1.0.0
author: rootlink contributors
ai-contributors: unknown (up to 3.1.0), Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: The metadata header, description and comment style of every hand-written code file (Python, shell, JS ...). Use whenever you create a code file, change what one does or needs, write functions or docstrings, or see a header that is missing or out of date. Not for YAML, Markdown, JSON or generated files.
---

# Code file header

- <purpose>
    - anyone opening a code file learns from its first lines, without reading the code
        - **what the file is, why it's there, what it needs to work, who wrote it, how current it is**
    - "what it needs" matters most when code can run in more than one environment
        - several venvs, a bundled interpreter, a host application
        - importing a file into the wrong one fails in confusing ways; the header is where the reader finds out first

## Which files

- **yes:** every hand-written plain-text file that allows comments
    - `.py`, `.ps1`, `.sh`, `.bat`, `.js`/`.ts`, `.toml`, `.ini`, `.cfg`, and the like
- **no:**
    - YAML files (their comments explain single settings instead)
    - Markdown (docs have their own change-log rules, see `documentation-update`)
    - JSON (no comments)
    - `.gitignore`
        - no metadata block, no author/date/disclaimer
        - plain comments explaining what's ignored are fine
    - generated files, e.g. `requirements.txt` from `pip freeze` (regenerating would wipe the header)
    - anything under `.venv/`, build/output folders, or folders the project marks as legacy or temporary

## The pattern

Two parts at the very top, after a shebang/encoding line if there is one:

1. **Metadata block**
    - the four fixed fields between two separator lines, in the file's comment syntax
    - each separator is exactly 91 characters (`# ` plus 89 dashes)
    - keys lowercase, padded with spaces (not tabs) so the colons line up
    - continuation lines indented to the value column
2. **Description**
    - Python: the **module docstring**, right below the block
        - a comment before the docstring doesn't stop it being the docstring
    - other files: comment lines below the block
    - include a section only if it has content
        - never pad with "None" or restate the code
    - the four fields are always there

```python
# -----------------------------------------------------------------------------------------
#   author          : <git contributors, comma-separated>
#   ai-contributors : <"<model name> (<model id>)", comma-separated, or none>
#   last update     : <YYYY-MM-DD>
#   disclaimer      : Provided as is, without warranty of any kind; use at your own risk.
#                     Check outputs before relying on them.
# -----------------------------------------------------------------------------------------
"""
<One line: what this file is.>

<What it does: the main steps or responsibilities, 1-5 lines.>

<Why it exists / who uses it: its callers (e.g. "called by main.py step 3"), and what
would break or be duplicated without it.>

Requires: <which environment: e.g. this folder's .venv, or a host app's bundled Python>;
<config files, .env keys, external binaries, network>.

Inputs -> outputs: <files/config it reads> -> <files it writes / what it returns>.

Run: <command, only for scripts and entry points>

<Gotchas: non-obvious constraints, each with its *reason* -- "X must happen before Y,
because Z".>
"""
```

The same in another language:

```powershell
# -----------------------------------------------------------------------------------------
#   author          : <git contributors>
#   ai-contributors : <AI models, or none>
#   last update     : <YYYY-MM-DD>
#   disclaimer      : Provided as is, without warranty of any kind; use at your own risk.
#                     Check outputs before relying on them.
# -----------------------------------------------------------------------------------------
# setup.ps1 -- <one line: what this file is.>
# <What / why / Requires / Run / gotchas, as above, only where there's content.>
```

## Header variants

- <purpose>
    - named reference headers to choose from, filled in as real examples
    - new file: use `standard` unless the variant's "use for" fits or the user picks another
    - a file that already has one of them keeps it
    - a new variant gets added here with a name, a "use for" line and a filled example

1. **`standard`**
    - use for: code files in a repository (Python, shell, PowerShell, config ...)
    - fields and rules: "The pattern" above and "The four fields" below
    - example
        ```python
        # -----------------------------------------------------------------------------------------
        #   author          : Jane Doe
        #   ai-contributors : Claude Opus 5.5 (claude-opus-5-5)
        #   last update     : 2026-10-05
        #   disclaimer      : Provided as is, without warranty of any kind; use at your own risk.
        #                     Check outputs before relying on them.
        # -----------------------------------------------------------------------------------------
        """
        Renames exported files to the project naming scheme.
        """
        ```

## The four fields

1. **author**
    - everyone who committed to the file, in order of first commit
        - `git log --follow --reverse --format=%an -- <file> | awk '!seen[$0]++'`
    - a new, not yet committed file: the current `git config user.name`
    - when you change a file, add that user if missing
    - never remove anyone, never an AI model
2. **ai-contributors**
    - every AI model that wrote or edited the file's content
        - exact model name plus model ID it ran as, comma-separated: `Claude Opus 5.5 (claude-opus-5-5)`
    - append your own entry when you change the content and aren't listed yet
        - header-only edits don't count (same rule as `last update`)
    - never remove entries, never guess
        - may have had AI help before this field existed: `unknown (before YYYY-MM-DD)`
        - only humans touched it: `none`
    - mirrors the `ai-contributors` field in skill frontmatter (see `add-new-skill`)
3. **last update**
    - date (`YYYY-MM-DD`) of the file's last change **outside its header** (code, or what the file does)
    - set it to today whenever you change the content
    - header-only edits (wording, a new author, this pattern itself) don't change it
        - otherwise every header retrofit would make all files look new
    - for a file you didn't change: `git log -1 --format=%cs -- <file>`
4. **disclaimer**
    - exactly the two lines above, identical everywhere, so a search finds every file that has one

- <optional field: `template`>
    - only in a file copied from a versioned project template (e.g. a tool's `main.py` made from `_template/`)
    - placed after `last update`: `#   template        : 1.0.0`
    - records which template version the file came from
        - `grep -r "template        :"` shows which copies are behind
    - copies never import or link the template
    - upgrading: apply the template's changelog entries newer than this version, then bump the field
    - files not made from a template don't have it

- <files with their own header pattern>
    - a file that already starts with the user's own established header keeps it
        - don't convert it to the metadata block above
        - keep its separators, key names, indentation and date format exactly as they are
    - update its fields on every content change instead
        - `version`: semver `MAJOR.MINOR.PATCH`, bumped on every content change
            - major: behaviour the user relies on changes or is removed
            - minor: a feature or step is added
            - patch: fixes, comments, layout
            - an older non-semver value (e.g. `v1.8`) becomes semver at the next bump (`1.9.0`)
        - `last update`: the date of the last content change, in the format the file already uses (e.g. `05-Oct-2026`)
            - an older `date` key becomes `last update` at the next edit
        - `ai-contributors`: same rules as in "The four fields" (append-only, model name plus model ID)
        - `author`: never change it, the file's own author name (often a handle) stays
    - the description goes below the header, in a `notes` section if the file has one

## Language-specific rules

- this skill covers only the header and comments; how to write the code in a particular language lives in that language's own skill
- a language skill can restrict the header (e.g. no `;` in comments), never replace the header variants here

## Rules for the description

1. **Proportional, not boilerplate.** The size follows the file's complexity:
    - `__init__.py` of a plain package: 1-2 lines on what it contains (for a registry, how entries get added)
    - small data/helper module: summary plus 1-3 lines
    - entry point, or a module with a runtime requirement, side effects or a subprocess: the full pattern
2. **`Requires:` is mandatory** whenever the file needs anything beyond a plain import in its own environment
    - a specific venv or interpreter, config files, `.env` keys, an external binary, git, network access
3. **Say *why*, not just *what*.**
    - "Runs the binary offscreen because ..." is the level
    - a decision's history (which bug, which failed attempt) belongs here when it prevents someone from undoing it
4. **English**, like the rest of the code docs
    - user-facing CLI output follows the project's own language
5. **Keep it true.**
    - when a change alters what a file does, needs, reads or writes, update the description and `last update` in the same change
    - a stale header is worse than a short one
6. **Point, don't duplicate.**
    - link to the file that owns a detail (`see <path/to/owner.py>`) instead of copying its explanation
    - READMEs and docs link to headers, not the other way round
7. **Keep it short.**
    - a one-line summary, then only what the code doesn't show
    - state each fact once; before saving, delete every line a reader wouldn't miss

## Comments and docstrings in the code

- <goal>
    - reliable information with no verbosity: say what the code can't, nothing more

1. **Google-style docstrings** (`Args:` / `Returns:` / `Raises:`)
    - read well as plain text and in editor hovers
    - NumPy style is twice as tall, reST (`:param x:`) is hard to read unrendered
2. **Type hints carry the types**, so docstrings never repeat them
    - `def resize(src: Path, width: int) -> Path`
3. **One line is enough** when the name and signature already explain the function
    - add `Args:` / `Returns:` / `Raises:` only for what isn't obvious
        - units, allowed values, side effects, what `None` means, which errors a caller should expect
4. **Inline `#` comments say why, never what.**
    - "`# sorted so reruns rename in the same order`" earns its place
    - "`# sort the list`" gets deleted
5. **Section dividers** inside a file, if the project uses them
    - the same 91-character separator as the header, with a short lowercase label
6. **Multi-line docstrings open with `"""` alone on its line**
    - the summary starts on the next line (some formatters break on text right after the opening quotes)
    - covers the module docstring and every multi-line function/class docstring
    - one-line docstrings stay on one line: `"""Defines the CLI."""`
    - code that reads the summary from `__doc__` must `.strip()` first: `__doc__.strip().splitlines()[0]`
    - example
        ```python
        def load_settings(args: argparse.Namespace) -> dict:
            """
            Merges settings: CLI flags > .env > config.yaml > defaults.

            Returns:
                Settings with path values made absolute (relative ones resolve against the
                tool's folder, not the shell's cwd).
            """
        ```

## Checking

- list files whose header is missing a field (run from the repo root)
    ```powershell
    git ls-files -co --exclude-standard -- "*.py" | ForEach-Object { if (-not (Select-String -Path $_ -Pattern "^#\s+disclaimer\s+:" -Quiet)) { $_ } }
    ```
- for anything listed, apply the pattern
    - a short description is fine for a trivial file
    - the four fields are never optional

## Changelog
- 1.0.0 — first public version
