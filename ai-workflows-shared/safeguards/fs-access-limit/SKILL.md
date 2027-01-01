---
name: fs-access-limit
version: 1.0.0
author: rootlink contributors
ai-contributors: unknown (up to 1.2.0), Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Hard safety contract for every file operation. Stay inside the working folder and the symlinks the user made in it, never create symlinks, ask before writing, and treat _documentation/ as read-only except where its rules or write-exceptions.json allow it. Use before any file read, write, delete, script run or path resolution, even when the user doesn't mention safety.
---

# FS Access Limit

- <purpose>
    - limits the agent's filesystem access to a boundary: the working folder plus every symlink the user made anywhere in it, including symlinks of symlinks inside their targets
    - reading inside the boundary is free, symlinked content included
    - everything outside it is strictly forbidden, except the agent's own notes folder and session scratchpad, and the screenshot folder through the `visual` script (rule 10)
    - writing
        - inside the working folder: once per batch, approved by number or range from a numbered list
        - through a symlink: forbidden, except the folders named in rules 8 and 9, and the root-level `data/` / `.data/` links (rule 11)
    - enforced in Claude Code by the hook `ai-workflows-shared/_settings/hooks/fs_guard.py`, linked into `.claude/` by `link_skills.py`
        - it blocks symlink creation, writes outside the project or through unlisted symlinks, and shell commands naming paths outside the project
        - it is a floor, not the whole contract: every rule below still applies

## The Contract

1. **Define the boundary first.**
    - at the start of any file-touching task, establish the working directory
        - e.g. the project root, or whatever the user specifies
    - the boundary is the working directory plus the target of every symlink inside it, at any depth
        - e.g. `<course>/linked_content` → a folder in the user's cloud storage: inside
    - symlinks of symlinks extend it: a symlink that already exists inside the boundary (e.g. inside a symlinked folder) adds its target too, at any depth
    - the agent never creates symlinks, so only links the user made can extend it
    - it is the hard boundary for the rest of the task

2. **Resolve before you touch.**
    - before any read, write, delete or execute, resolve the path (following symlinks)
    - it is inside the boundary if
        - its real path is inside the working directory, or
        - it is reached through a chain of existing symlinks that starts anywhere in the working directory, and at every step stays inside the current symlink's target
            - e.g. `_documentation/` → `<source-of-truth>/projects/<project>/`, which holds `ai-workflows-shared/` → `<source-of-truth>/ai-workflows-shared/`: all of it is inside
    - check the boundary on the fully resolved path, not just its first part
        - `<symlink>/../..` starts inside and ends outside, so it is outside
        - `..` is checked against the target of the symlink it is used in, not the folder that holds the link
    - a symlink chain that loops, or can't be fully resolved, is unclear: rule 5
    - anything else is outside

3. **Reading inside the boundary is free.**
    - reading, listing, searching and traversing need no question
        - in the working directory and in every symlinked folder and all its files and subfolders, at any depth, alike
    - writing is a separate matter: rule 7
        - writes through a symlink are forbidden outside rule 8's exceptions; no looser standard for "it's just a symlink"

4. **Outside the boundary is strictly forbidden.**
    - no reading, writing, executing or changing directory into anything outside it
        - not "just to check", not "just this once", not with the user's go-ahead
    - only exceptions, the agent's own working space:
        - its persistent notes folder (memory about the user and how to work with them)
        - its session scratchpad (throwaway files for the current session)
        - read and write there without asking
        - never put project files, code or copies of anything from outside the boundary there
    - one more, narrow exception: the user's screenshot folder through the `visual` skill (rule 10)
    - running installed tools (on PATH: compilers, build tools, git, interpreters) is allowed
        - the tool's own access to its installation and system files is not the agent's access
        - every path the agent passes to the tool must be inside the boundary
    - a command run in or on a symlinked folder (at any depth of the chain) must not reach above that folder
        - e.g. git finds the repo root above a symlinked folder: limit it to the folder's path (`git -C <folder> diff -- .`)
    - installing software and changing global or user config (package managers, global git config, editor or agent settings) is forbidden
        - give the user the command and let them run it
    - if a task needs something outside: say so, and the user decides whether to add a symlink themselves

5. **Fail closed, not open.**
    - a path whose status is unclear (can't resolve, unclear symlink chain, odd permissions) counts as *outside* the boundary, so it is forbidden
    - never assume access is fine because it would be convenient

6. **Flag, don't silently skip.**
    - if a requested operation would cross the boundary, don't quietly omit it
    - tell the user what was blocked and why, so they can decide whether to add a symlink

7. **Every write asks first: per batch in the working folder; through symlinks only where rule 8 allows it.**
    - being inside the boundary (rules 1-3) is necessary but never sufficient to write a file
    - which branch applies depends on the resolved path (rule 2)
        - resolves outside the working folder through a symlink: forbidden, unless rule 8 or rule 9 names it as an exception; then the branch that rule names (per-file, batch, or no question for the prompt log)
            - e.g. linked course material in cloud storage: read freely, never write
        - resolves inside the working folder: batch branch
        - unclear: forbidden (rule 5)
    - <per-file branch: writes through a symlink, rule 8 exceptions only>
        - before creating, overwriting or deleting the file, ask the user and wait for their go-ahead
        - one approval covers one file and one write
            - no matter how small or obviously correct
            - no matter how many similar writes were approved earlier in the same task
            - no matter how mechanical (re-running a linker script, regenerating a symlink, a one-line fix)
        - never batched with other files, never carried over to the next file or the next write of the same file
    - <batch branch: writes inside the working folder>
        - before the first write, list every planned create/overwrite/delete as a numbered list
            - one line per file: the path and what changes
        - ask once for the whole list; the user answers with numbers or ranges
            - e.g. `1-10`, `1-4, 5-7`, `1-3, 6`, `none`
        - write only the approved numbers; leave the rest untouched and say so
        - a file not on the list, or a change beyond what its line said, needs a new batch question
        - an approval covers that batch only, never later batches
        ```text
        Planned writes:
          1. src/a.cpp — rename foo() to bar()
          2. src/a.h — same rename in the declaration
          3. CMakeLists.txt — add src/b.cpp
        Which may I write? (e.g. 1-3, 1-2, none)
        ```
    - <both branches>
        - no blanket approval for future writes, no "auto" mode, no silent write-then-report
        - a mixed task asks both ways: one batch question for the working-folder files, a separate per-file question for each symlinked file
    - <symlinks>
        - creating a symlink widens the boundary, so the agent never creates one
            - not with the user's go-ahead, not through a linker script, not by retargeting an existing link
            - give the user the command or script run and let them do it
        - deleting a symlink narrows the boundary: each one needs its own question, even inside the working folder

8. **`_documentation/` is read-only for AI, except the two skill folders and the monthly prompt log.**
    - `_documentation/` holds the user's own notes: process logs, notebooks, changelogs, time logs
        - AI never creates, edits, moves or deletes anything there
        - not even when asked to "update the docs" or when a skill like `documentation-update` would otherwise apply
        - not even with a go-ahead under rule 7 — this rule overrides it
    - only exceptions, the skill master trees:
        - `_documentation/ai-workflows-shared/` (skills for every project, plus its `_scripts/` and `_templates/`)
        - `_documentation/ai-workflows-private/` (this project's own skills)
        - writable, but they are reached through symlinks, so every write needs rule 7's per-file go-ahead
    - one narrow exception, the prompt log (`process-log` skill):
        - `_documentation/prompts/<YYYYMM>-prompts.md` may be **created and appended to without asking** -- it overrides rule 7 for this case only
        - what may be written: day lines `- [YYYYMMDD-<model id>]`, the user's own prompts, word for word, each with a time mark ` [HH.MM]`, and the agent's one-line `< ` summaries of its context-clear questions or proposals, nested under the prompt they answer -- nothing else
            - no full agent answers, other summaries, headings, fixes or reformatting
        - nothing existing is ever edited, moved, reordered or deleted; other files in `prompts/` are not touched
    - further folders in `_documentation/` are writable only when the project's `.claude/write-exceptions.json` lists them (rule 9)
        - `link_skills.py` adds the standard entries and creates their folders; this skill keeps no copy of them
        - an entry's `note` says when it may be used, and binds the agent like a rule here
            - e.g. "only when the user directly asks for a report": never on the agent's own initiative, a finished task or a suggestion is not a request
        - the user's direct request for that file is the go-ahead for it; the hook still asks when the mode is `ask`
    - the user's own logs `_documentation/progress/` and `_documentation/process/` have no exception: never written to, not even a prompt or a time mark
    - reading anything in `_documentation/` stays allowed (rule 3)
    - if a task seems to need a change there, show the proposed text in chat and let the user apply it

9. **Per-project write exceptions: named symlinked folders, named file types, batch-approved.**
    - some projects let the agent write through specific symlinks, because the user reviews the result where the link points (e.g. rendered in another app)
    - each exception names the project, the symlinked folder pattern and the allowed file types; nothing else is covered
        - other file types in the same folder: forbidden, as any write through a symlink
        - deleting a file there: its own question, per file
        - creating, retargeting or deleting the symlink itself: rule 7 `<symlinks>` still applies
    - writes are approved like working-folder writes: rule 7's batch branch, numbered list, approved by number or range
    - before overwriting a file there, read it first: it may hold the user's own work
    - the list: each project's `<project>/.claude/write-exceptions.json` is the one list of its exceptions; the hook enforces it, and this skill keeps no copy
        - `{"writable_links": [{"path": ".linked_projects/<repo>", "mode": "ask"}]}`; `mode`: `allow` or `ask` (Claude Code asks the user on every write); optional `"types": [".md"]`
        - `path` may be the symlink itself or a folder inside it (`.linked_projects/<repo>/<folder>`), to keep the rest of the linked repo read-only
        - to see a project's exceptions, read its file; an entry not in the file is not an exception, whatever an earlier session or note says
    - changing the list: only on the user's explicit command (e.g. "add X as an exception", "give yourself an exception for X")
        - never on the agent's own initiative, not to unblock a task, not as a suggestion carried out in the same step; the agent may propose an entry and wait
        - on the command: add or change exactly what was asked, as narrow as fits it (the subfolder, not the whole repo; file types where clear; mode `ask` unless the user says `allow`), then show the entry in the reply
        - the hook still asks on every change to the file (it guards the agent's own rules)
        - removing an entry is also only on the user's command

10. **The screenshot folder: only through the `visual` skill's script.**
    - applies only where the optional `visual` skill is linked; otherwise the folder is outside, like any other
    - the user's screenshot folder (`SOURCE` in the `visual` skill's `scripts/visual.py`) is outside the boundary, but the user allows one thing there
        - running `visual.py --take N` (or `--dry-run`), which lists the images and moves the N newest into the project's `input/`
    - only when the user asks for it (`/visual N`, "my last screenshot")
    - nothing else: no listing, reading, opening, copying, deleting or `cd` there with any other tool or command, not even "just to check"
    - the moved files are inside the boundary afterwards, in `input/`, and are read from there
    - the command names only the script, never the folder, so the Claude Code hook does not see it: this rule is the guard

11. **Data links: `data/` and `.data/` are writable without asking.**
    - the user keeps a project's personal data in a separate data repository and links it into the project, so it is backed up apart from the code
    - a symlink named `data` or `.data` directly in the project root, made by the user, is writable through
        - creating, editing, moving and deleting files and folders there needs no question: no per-file go-ahead, no batch list -- this overrides rule 7 for these folders only
        - reading stays free (rule 3)
        - still forbidden there: creating, retargeting or deleting any symlink (rule 7 `<symlinks>`)
    - only these two names, only directly in the project root, only links that already exist
        - the agent never creates, retargets or deletes them (rule 7 `<symlinks>`)
        - other symlinks keep rules 7-9
    - the hook allows them on its own (built-in `allow` entries); no `write-exceptions.json` line is needed

## What this skill does NOT cover

- network egress restrictions (separate concern)
- credential/secret handling
- destructive-but-in-bounds operations (e.g. recursive delete inside the working folder)
    - this contract only governs *where* and *whether permission was asked*, not *how destructively*

## Quick self-check before any filesystem action

- [ ] Is the fully resolved path inside the working directory, or inside a symlinked folder reached through a chain of existing symlinks starting anywhere in it?
- [ ] If not, is it my own notes folder or session scratchpad, or the screenshot folder through `visual.py` on the user's request (rule 10)? Otherwise → forbidden, flag it
- [ ] If I run a tool: are all paths I pass it inside the boundary, and does it stay below any symlinked folder it runs in?
- [ ] Is this an install or a global/agent settings change? → hand the user the command
- [ ] If this is a write (create/overwrite/delete)
    - [ ] is it under `_documentation/` but outside `ai-workflows-shared/` and `ai-workflows-private/`? → don't, propose the text instead -- unless it only creates or appends to the monthly prompt log `_documentation/prompts/<YYYYMM>-prompts.md` (rule 8); `progress/` and `process/` never
    - [ ] does it resolve through a symlink? → is it a root-level `data/` or `.data/` link (rule 11)? then write without asking (no symlinks); otherwise forbidden unless rule 8 or rule 9 names the folder (and, for rule 9, the file type); then have I asked as that rule requires -- this specific file (rule 8) or in an approved batch (rule 9)?
    - [ ] is it inside the working folder? → is it on a numbered list the user approved in this batch, with this change?
    - [ ] does it create or retarget a symlink? → don't, hand the user the command
    - [ ] does it delete a symlink? → have I asked for this specific link?
- [ ] If unsure — have I stopped to ask, rather than guessed?

## Changelog
- 1.0.0 — first public version
