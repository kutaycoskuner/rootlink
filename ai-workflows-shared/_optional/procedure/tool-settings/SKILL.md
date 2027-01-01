---
name: tool-settings
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Where the settings of a script or tool live (config.yaml, example config, CLI flags, .env for secrets only), which one wins, and how paths and output folders behave. Use when you create a tool, add or change a setting, flag, path or config file, or the user asks where a setting goes or how the first run behaves.
---

# Tool settings

- <purpose>
    - every tool finds its settings the same way, so a user who knows one tool knows them all
    - personal paths and secrets never reach git
    - a fresh checkout runs out of the box on bundled example data

## The contract

1. **Three settings sources, fixed precedence.** Later sources override earlier ones:
    1. defaults in code (`DEFAULTS` in the entry point)
    2. `config.yaml`
    3. command-line flags
    - flags default to `None` in argparse, so an unset flag never overrides config
    - every setting is written in the config and read from there; a flag given on the command line overrides it for that run only
        - every `config.yaml` key has a matching flag (`max_session_hours` -> `--max-hours`, a list as a comma-separated value, a boolean as `--x` / `--no-x`)
        - every flag that sets something has a `config.yaml` key; only command words (`--run`, `--help`) and secrets have none
        - a flag never writes back to `config.yaml`

2. **Each kind of setting has exactly one home.**
    - every file that holds secrets or personal data is committed only as `<file>.example`, next to the real file
        - the name is the real file's name with `.example` added at the end: `config.yaml` -> `config.yaml.example`, `.env` -> `.env.example`
            - so the real name stays a prefix and both sort side by side
        - same keys and structure as the real file, with obviously fake placeholders (`192.168.x.x`, `example.net`, `<your-token>`) that keep the value's format, so a public reader sees what the file looks like
        - the real file is gitignored; `.gitignore` keeps `!*.example`, so a broad rule such as `.*` doesn't hide `.env.example`
        - a tool or project still using the old `config.example.yaml` name gets it renamed (`git mv`) when it's next migrated, not in a separate sweep
    - `config.yaml.example`: committed defaults with comments; no personal paths
    - `config.yaml`: the user's own copy; gitignored (`**/config.yaml`); holds personal paths
    - flags: a one-run override of any `config.yaml` setting (rule 1)
    - `.env`: **secrets only** (API keys, tokens); gitignored; keys listed in a committed `.env.example` with placeholder values
        - only in tools that read a secret; a tool that needs none has no `.env.example`, no `load_dotenv`, no `python-dotenv`
        - the project template ships them as an explicit part to copy when needed, not as a requirement
        - read in code with `os.getenv("NAME")` where needed; never merged into the settings
        - style, the same in `.env` and `.env.example`
            - keys in `UPPER_SNAKE_CASE`, named after the service they belong to (`DISCORD_WEBHOOK_URL`, not `WEBHOOK_URL`)
            - values in double quotes (`KEY="value"`), so editors highlight them
            - a comment above each key: what it is and where to get it
            - `docker run --env-file` keeps the quotes as part of the value: code strips surrounding quotes when reading (Compose's `env_file` and dotenv tools remove them themselves)
        - never paths or behaviour: two files holding the same setting override each other silently
        - e.g. a path key in `.env` beats the same path in `config.yaml`, and the tool quietly ignores the folder its config points at
    - deciding between `.env` and `config.yaml`
        - rule of thumb: would leaking it grant access or cost money? Then `.env`, otherwise `config.yaml`

        | | `.env` | `config.yaml` |
        |---|---|---|
        | Holds | secrets: anything that grants access or costs money if leaked | everything else that controls the tool |
        | Examples | API keys, access tokens, passwords, webhook URLs with a token, connection strings with credentials | input/output paths, `relative_to`, modes, patterns, sizes, thresholds, `dry_run`, usernames and IDs that aren't secret |
        | Read by | the code that needs it, with `os.getenv("NAME")` | `load_settings()`, merged with defaults and flags |
        | Committed template | `.env.example`: key names, placeholder values | `config.yaml.example`: working defaults with comments |
        | Never | paths or behaviour settings | secrets |

        - say the same in the README and in the headers of `config.yaml.example` and `.env.example`, so the user sees it where they edit

3. **The first real run offers to create `config.yaml`.**
    - copy `config.yaml.example` to `config.yaml` only after a `y` (`inform-and-confirm-each-step`)
        - a byte-identical file copy (`shutil.copyfile`), never re-written text: on Windows a text round-trip turns LF into CRLF, and the copy would no longer diff cleanly against an updated example
    - on `n`, without a terminal, or in a dry run: create nothing, read the example for that run, and say so
    - a bare run creates nothing either (`no-args-usage-guide`)
    - every later run compares `config.yaml` with the example and, when they differ, offers to update it
        - the copy is made once, so it goes stale whenever the example gains or drops a key
            - e.g. a copy made before the example gained a key keeps running on the default for it, and nobody notices
        - detection: compare content, never file dates
            - modification times lie: a copied, synced or restored folder, or a "keep" that touches the file, silences the prompt while the files still differ
        - compare the top-level keys only
            - the values are the user's own; differing values are the point of the copy, not a reason to update
            - a nested block may hold the user's own entries (e.g. a mapping of field names), so comparing inside it would flag the user's data
            - comment-only changes to the example don't count
        - show what differs: missing keys (defaults used) and unknown keys (ignored)
        - choices: merge (new example text, the user's values written back, dropped keys listed), replace (fresh copy), keep (writes nothing; asked again on the next run, until the keys match)
        - merging reads quoted values whole, so a `#` inside quotes (e.g. a color `"#ffffff"`) isn't taken for a comment
        - back up the old file first (e.g. `config.yaml.bak`, gitignored); no terminal or a dry run writes nothing
    - <reference>
        - `ensure_config()`, `update_config()` and `merge_config_text()` in the project's template (e.g. `_template/main.py`)

4. **Ship example data that the default config processes.**
    - `example/input/` is committed (e.g. `!**/example/input/` when `**/input/` is ignored)
    - `example/output/` is gitignored
    - the example config points at it, so `--run` on a fresh checkout shows what the tool does
    - tools without input files: the example config itself is the example
    - the samples cover the tricky cases (collisions, empty results, mixed case ...), so the example doubles as a test fixture

5. **Paths: absolute or relative, and `relative_to` decides the base.**
    - absolute paths are used as-is
    - relative paths resolve against
        - `relative_to: tool` (default): the tool's own folder, so a command gives the same result from any folder
        - `relative_to: cwd`: the folder the command runs in
    - an invalid `relative_to` value stops with a clear message, never a silent fallback
    - what you type decides absolute vs. relative; `relative_to` only matters for relative paths
    - `config.yaml.example` and the README show all three cases, e.g.
        ```yaml
        #   input: C:/Users/me/photos   -> exactly that folder (absolute; relative_to is ignored)
        #   input: example/input        -> <this tool's folder>/example/input   (relative_to: tool)
        #   input: photos               -> <folder you run the command in>/photos (relative_to: cwd)
        relative_to: tool         # base for relative paths: "tool" (default) or "cwd"
        ```
    - Windows paths in YAML: use `/`, or single quotes around a path with `\` (double quotes turn `\U` into an escape)

6. **Tools that change their input files offer `output_dir`.**
    - e.g. renaming, converting or editing files in place
    - name the folder settings `input_dir` and `output_dir` (flags `--input-dir`, `--output-dir`) in new tools, so a key says it holds a folder
        - existing tools keep their key names until they're migrated; a rename goes through rule 3's update prompt
    - `output_dir` empty (or `--in-place`): change the files themselves
    - `output_dir` a folder (or `--output-dir DIR`): write changed copies there, originals stay unchanged
    - `output_dir` that resolves to the input folder (compare resolved paths, so `dir/.` or a relative spelling counts too): also in place
        - change the files themselves and say so in the preview
        - never write copies next to the originals: every file would exist twice, and copy mode's "overwrite what a previous run left" would silently overwrite input files
    - code default without an `output_dir` key: the tool's original behaviour, so older configs keep working
    - the example config writes copies, so the committed example data never changes

7. **Destructive or bulk work previews first.**
    - `--dry-run` (and `--no-dry-run` when config can turn it on) shows what would happen and writes nothing
    - in-place changes ask for confirmation after the preview

8. **Tools that analyse or report print by default; result files are opt-in.**
    - the plain `--run` computes and prints the result; nothing is written
    - writing result files (CSV, reports, exports) is a setting with a flag, off by default: `write_<kind>: false` / `--<kind>` / `--no-<kind>`
    - without it, the run ends with one line saying nothing was written and how to turn it on
    - `--dry-run` still wins: with both, nothing is written
    - tools whose purpose is to change files (rename, convert, resize) are the opposite case: rules 6 and 7

9. **Whatever depends on the user's data is a setting, not a constant.**
    - accepted formats (date styles, patterns), thresholds and limits go in `config.yaml` as a value or a list, with the shipped defaults in `DEFAULTS`
    - a new input style is then a config edit, never a code change
    - lists take a comma-separated flag (`--formats "a,b"`), validated with a message naming the bad value and the valid choices

## When you add or change a setting

- put it in `DEFAULTS`, `config.yaml.example` (with a comment) and the README's settings table
- add the matching flag too (rule 1), and list it in the README's settings table next to its key
- add an `.env` key only for a secret, list it in `.env.example`, and read it with `os.getenv`; never a path or setting
- check the precedence with one run per source (config, flag)
- name it for what it does, and keep paired values symmetric
    - pairs read alike: `this_week` / `last_week`, never `week` / `last_week`
    - settings with different jobs don't share value names (a grouping `week` vs a calendar window `this_week`), so a value can't be put in the wrong one by accident
    - a renamed value fails with the list of valid ones; never silently mapped
- if the project has a versioned template, change it there first and log it in the template's changelog

## Quick self-check

- [ ] Does a fresh checkout (no `config.yaml`, no `.env`) run on the example data?
- [ ] Is every personal path in `config.yaml` (gitignored), and none in `.env`?
- [ ] Does a dry run write nothing, including no `config.yaml`?
- [ ] Does every `config.yaml` key have a flag, and every setting flag a key?
- [ ] Do relative paths resolve the same from another working directory (with `relative_to: tool`)?
- [ ] Can the user choose in place vs. copies, if the tool changes its input files?
- [ ] If the tool reports: does a plain run only print, with result files behind a flag?

## Changelog
- 1.0.0 — first public version
