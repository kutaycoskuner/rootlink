---
name: no-args-usage-guide
version: 1.0.0
author: rootlink contributors
ai-contributors: unknown (up to 1.0.0), Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: A script does nothing without an explicit command word such as --run or --init; a bare run prints its help. Use whenever you add or change an entry point, its flags, modes or tasks, or the user says a bare command did something unexpected.
---

# No command word = usage guide

- <purpose>
    - a bare `python main.py` that immediately processes everything it finds
        - is surprising, can be slow, and writes output nobody asked for
    - a setting flag alone (`python main.py --input X`) starting work is the same surprise one step later
    - but an entry point exists for convenience: a flag that names a task (`--init`) already says "do this", so asking for `--run` on top only adds typing
    - the rule: **nothing runs without a command word; otherwise the script explains itself and stops**

## The rules

1. **Without a command word, no side effects.**
    - command words
        - `--run`: the tool's default work, with the config's settings
        - a flag that names one task: `--init`, `--test`, `--up` ...
            - the flag is the request itself; it runs without `--run`
            - name it as a verb or task, so it reads as an action, not a setting
            - several task flags in one tool: a mutually exclusive argparse group, so two tasks can't be mixed by accident
    - everything else is a modifier or setting (`--dry-run`, `--input X`, `--csv`): it changes how a command runs, never starts one
    - without a command word, don't process, install, prompt, run environment checks or touch output folders
    - bare run: print the guide, exit 0 (it's help, not an error)
    - modifiers or settings but no command word: print the guide, then the same command with a command word added, exit 2
        - e.g. `Nothing run: add --run to start, e.g. python main.py --run --csv`
        - a tool with task flags suggests the most likely one: `Nothing run: add a command, e.g. python main.py --init --dry-run`
        - the user sees what would have happened and copies one line to do it
    - a command that writes still asks before each write (`inform-and-confirm-each-step`): the convenience is less typing, never skipped confirmation
2. **The guide is the `--help` text, nothing else.**
    - a bare run prints exactly what `--help` prints: one place, never two versions drifting apart
    - order: one-line description, the flags, then the examples (argparse `epilog`, raw formatting), then a pointer to the README
    - the module docstring stays the file's description (`code-file-header`) and isn't printed; its `Run:` line points to `--help`
3. **The help shows the values a run would use.**
    - each setting's flag ends with its current value: `(now: example/input)`, lists comma-joined, booleans `on`/`off`, empty `none`
    - read from `config.yaml`, or the example config until it exists, merged on the code defaults
    - read only: never prompts, never writes, never fails (a broken file just leaves the defaults)
    - so the user checks what a run will do before running it
4. **The examples are short and runnable.**
    - one line per command, aligned, each with a one-phrase description
    - covers the typical `--run` and each task flag, each mode, a one-run override of a setting, `--dry-run` (if the tool writes), "everything" (if it has one)
    - real folder names, config keys and input names from the tool's own defaults or config, not `<placeholder>` values
    - list what's available when there's a choice (e.g. the configured modes)
5. **"Everything" is explicit.**
    - a keyword on an existing flag (`--target all`), not a separate flag
    - reserve that keyword: no config entry may be called `all`
6. **Tools that write, rename or delete files offer `--dry-run`.**
    - prints what would happen, changes nothing
    - a modifier: used together with a command word (`--init --dry-run`, `--run --dry-run`)
    - mentioned in the examples
7. **Keep it in one place.**
    - one function builds the parser with the current values (e.g. `build_parser(current_config())`); `main()` uses it for both parsing and the guide
    - output language follows the rest of the tool's CLI

## When you change the CLI

- a new flag, mode, task or target kind gets its help line (with `now:` if it's a setting) and, if it's a common use, an example
- decide for each new flag: command word (runs) or modifier/setting (doesn't); a task the user will type often is a command word
- update every doc and skill example that relied on the old behaviour
    - grep for `python main.py` followed by nothing, a comment, or flags without a command word
- verify
    - bare run and `--help`: identical output, exit 0, no sign of work, no files touched
    - modifiers or settings without a command word: guide plus the suggested command, exit 2, nothing done
    - each task flag runs on its own and still asks before writing
    - the `now:` values match the config
    - each `all` keyword processes the expected number of targets
    - `--dry-run` writes nothing
    - conflicting flags are rejected by argparse

- <reference>
    - the project's template entry point, if it has one (e.g. `_template/main.py`)
        - `--run` starts a run with the config's settings, so "do the default work" is always explicit
        - `--dry-run` previews and writes nothing
        - a template whose step 1 still prints the module docstring is behind this rule: offer to bring it up to date (and every tool copied from it) instead of copying the old pattern
    - the pattern in code
        ```python
        parser = build_parser(current_config())   # help shows "(now: ...)" per setting
        args = parser.parse_args(argv)
        if not (args.run or args.init):           # command words: --run and each task flag
            parser.print_help()
            if argv:
                print("\nNothing run: add --run to start, e.g. python main.py --run "
                      + " ".join(argv))
            return 2 if argv else 0
        ```

## Changelog
- 1.0.0 — first public version
