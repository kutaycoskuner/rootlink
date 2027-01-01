# 02 Quick start

## What you need

- **Python 3.9+**: runs the linker, the tools and the guard hook; `python --version` must print a version
    - only `python3` exists: see [Troubleshooting](11-troubleshooting.md#python-is-called-python3)
- **Git**
- **An agent that reads skill folders**: `.claude/skills/` (Claude Code) or `.agents/skills/`
- **Symlink rights**
    - Windows: turn on Developer Mode in the Windows settings, or use an admin terminal
    - macOS, Linux: nothing to do

## Steps

1. **Make your private copy.**
    - on GitHub: "Use this template", then "Create a new repository", visibility **Private**
    - why not a fork: a fork of a public repository is public, and your source of truth will hold personal notes
    - the name is up to you; `source-of-truth` in these guides
    - clone it next to your projects
        ```bash
        git clone https://github.com/<you>/source-of-truth.git
        ```
2. **Connect a project.** In a terminal, in the folder `source-of-truth`:
    ```bash
    python tools/bind_project.py --run --project ../my-app --dry-run
    ```
    - expect: one `WOULD COPY` and two `WOULD LINK` lines, and nothing changed
    - the same line without `--dry-run` does it: `COPIED`, `LINKED`, `LINKED`
3. **Link the skills.** In a terminal, in the project's folder:
    ```bash
    python _documentation/ai-workflows-shared/_scripts/link_skills.py update --dry-run
    ```
    - expect: 14 skills as `WOULD LINK`, in two target folders, then settings, folders and ignore lines
    - the same line without `--dry-run` does it
    - a second `--dry-run` shows only `[OK]`
4. **Look at it in the agent.**
    - start a **new** session in the project: skills and hooks are read at the start
    - ask "which skills do you have?"; in Claude Code, `/hooks` lists `fs_guard.py` under PreToolUse
    - test the guard: ask for a file in the folder above the project; the answer must be a refusal by `fs_guard`
5. **Fill in the entry file.**
    - ask the agent to fill `_documentation/AGENTS.md` from the project, and check what it proposes
6. **Save the source of truth.**
    - commit and push it: it now has `projects/my-app/`
    - the code repository only shows a changed `.gitignore`; commit that too

Next: [use the skills](04-use-skills.md).

## Changes

- 2027-01-01 — first version
