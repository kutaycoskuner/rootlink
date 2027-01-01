# 09 Safety

## Two layers

| | Skills in `safeguards/` | Hook `fs_guard.py` |
|---|---|---|
| What | instructions the agent follows | a script that checks each file and shell call before it runs |
| Works in | every agent that loads skills | Claude Code only |
| Covers | everything written in them | places of writes, paths in commands, creating links |
| Can fail | the agent overlooks a rule | the command hides the path, e.g. in a script |

- neither is a sandbox; for code you don't trust use a container or a virtual machine

## What the hook does

- **blocks**
    - writing outside the project, or through a link that isn't listed
    - creating symlinks, including through the linker and `bind_project.py`
    - shell commands that name a path outside the project
- **asks you**
    - changes to shared or private skills
    - changes to its own settings and to the exceptions list
- **lets through**
    - everything inside the project; asking before those writes is the rule of `fs-access-limit`, not of the hook
- an error inside the hook blocks the call
- **Python missing or called otherwise: Claude Code reports a hook error and goes on without the guard.** Check `/hooks`, and test it once as in the [quick start](02-quick-start.md#steps).

## Let the agent write through a link

- `.claude/write-exceptions.json` in the project, a real file
    ```json
    {
      "writable_links": [
        { "path": ".linked_projects/<other>", "mode": "ask" },
        { "path": "<folder>/linked_notes", "mode": "allow", "types": [".md"] }
      ]
    }
    ```
    - `mode`: `ask` on every write, or `allow` without a question
    - `types`: only these file endings; leave it out for all
- keep the path as narrow as the task
- built in: a link named `data` or `.data` in the project's root is writable without asking

## Git and secrets

- the agent never commits or pushes; it writes the message, you run the command
- secrets stay out of every repository, private and encrypted ones included

## Before you publish anything from your source of truth

1. copy `personal-words.txt.example` to `personal-words.txt` and list your names, clients, projects and servers; the file is gitignored
2. run the check, in the folder of the source of truth
    ```bash
    python tools/check_personal.py --run
    ```
    - expect: `0 finding(s)`; project folders and your own words count as findings
3. publish into a **new** repository with a fresh history, never by making your source of truth public: old commits keep everything that was ever in them

## Changes

- 2027-01-01 — first version
