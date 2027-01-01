---
name: clean-main-entrypoint
version: 1.0.0
author: rootlink contributors
ai-contributors: unknown (up to 1.0.2), Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Keeps main.py or any entry script readable as a numbered list of steps, and how to split it without changing behaviour. Use when you add a flag, step or mode to an entry point, when main() or the file grows too long, or the user says main is messy or hard to follow.
---

# Clean main entry point

- <purpose>
    - the entry point is the first file anyone opens
    - reading it shows **what the program does, in which order**, not how each step works
    - the details live in functions whose names say what they do

## The rules

1. **The module docstring lists the algorithm.**
    - numbered steps, one line each
    - each names the function or module that implements it
    - if a step's order matters, say why in one sentence
        - e.g. "inputs are validated before the output folder is cleared, so a typo fails before anything is deleted"
2. **`main()` has the same numbered steps.**
    - each as a `# N. Name` comment followed by 1-5 lines: a call, or a tiny `if ... return`
    - nothing inline
        - no loops over items, no argparse definitions, no file handling, no prompts
3. **Size decides where the functions live.**
    - small tool (whole file under ~300 lines)
        - one file is fine
        - step functions sit above `main()` in the same file, under section dividers (see `code-file-header`)
    - larger tool
        - move the functions into modules beside the entry point (e.g. a `src/` package)
        - split by concern: CLI definition, settings/config loading, the core work, output writing, console handling
        - the entry point itself stays under 100 lines
        - a new concern that fits no module gets its own clearly named one, never back into the entry point
    - over the limit means a step has grown: move it out, don't compress the code
4. **Pass one settings object down.**
    - a dict or dataclass with the per-run values, instead of five loose parameters
5. **Names say what the function does.**
    - `select_targets`, `prompt_clear_output_dir`, `write_report`
    - not how: `helper`, `process`, `run2`
    - near-duplicate blocks become one function with the differing parts passed in
6. **Move, don't rewrite.**
    - user-visible behaviour, messages and help texts stay identical unless a change is intended
    - an intended change is named to the user as deliberate

## Reproducible procedure for a split/refactor

1. **Baseline first.**
    - with the *old* code, record logs of representative runs into a gitignored temp folder
        - e.g. `.temp/refactor/before_*.log`
    - runs to record
        - the bare run
        - `--help`
        - each mode/flag with real inputs: `python main.py <typical flags>`
    - feed stdin from `/dev/null` so prompts take their defaults
    - note exit codes and what each run reports having written
    - if the tool writes files, keep a copy of its output to diff
2. **Grep for importers** of what you're moving
    - `import main`, `main.<fn>`, README or skill mentions of the old function names
    - so nothing is left pointing at the old location
3. **Split** following the rules above
    - write the entry point last
4. **Diff.**
    - rerun the same commands into `after_*.log` and `diff` each pair (and the output files)
    - expected result: *no diff*
    - any difference must be an intended change you can name
5. **Error paths.**
    - mistyped arguments, missing inputs, `--help`
    - any built-in self-test or `--dry-run` must behave as before
6. **Count lines** and report them
    - `wc -l <entry-point> <new modules>`
7. **Docs and process**
    - update the README and any moved-function references (`documentation-update`)
    - report every step's output to the user as you go (`inform-and-confirm-each-step`)
    - file writes still need approval (`fs-access-limit`)

- <reference>
    - the project's template entry point, if it has one (e.g. `_template/main.py`), shows the pattern
        - the module docstring lists the numbered steps, each naming its function
        - `main()` repeats them as `# N.` comments, each followed by one call (`parse_args`, `ensure_config`, `load_settings`, `run`)
        - the step functions sit above `main()` under section dividers
    - a tool copied from the template keeps that shape while it grows; past the size limit, its step functions move into modules beside it

## Changelog
- 1.0.0 — first public version
