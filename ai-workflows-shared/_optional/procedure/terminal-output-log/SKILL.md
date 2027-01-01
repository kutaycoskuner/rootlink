---
name: terminal-output-log
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Commands the user runs are handed over wrapped with lg, so the output lands in .temp/self_logs/ and the agent reads it there instead of asking for copy and paste. Use when the user runs a build, install, test or diagnosis in their own terminal and you need to see the result.
---

# Terminal output log

- <purpose>
    - the user runs commands in their own terminal; the agent reads the result from a file
    - no copy and paste: the user says "done", the agent reads the newest log
    - the agent sees the whole output, not just the part that fit on screen or got selected
    - one file per run, with times, so earlier runs stay comparable

## The log files

- <location>
    - `.temp/self_logs/` in the project root
        - a project that still has only the older `_temp/` (and no `.temp/`): `_temp/self_logs/` instead; `lg` picks it itself and names the folder in its `[lg]` line
    - older logs: `.temp/self_logs/old/`
- <name>
    - `<YYYYMMDD-HHMMSS>-log-<terminal>.txt`, e.g. `20261009-162530-log-clang64.txt`
    - date and time of the start, so name order is time order
    - `<terminal>`: the shell the user runs it in, lowercase
        - MSYS2 / Git Bash: the `MSYSTEM` value (`clang64`, `ucrt64`, `mingw64`, `msys`)
        - other bash: `bash`
        - PowerShell: `pwsh`
- <content>
    - first line: `# start: <YYYY-MM-DD HH:MM:SS>  cmd: <command>`
    - then the full output, errors included
    - last line: `# end: <YYYY-MM-DD HH:MM:SS>  exit: <code>`

## Setup (once per machine and shell)

- <purpose>
    - makes `lg` a command in every new terminal of that shell
    - the profile file is outside the project: the agent gives the steps, the user runs them
- `<path-to-lg>`: the master copy of `scripts/lg.py` (the skills tree, not the `.claude/skills` symlink), written in the shell's own path style

1. **Check Python is on PATH in that shell.**
    - `python --version` prints a version (3.9+)
2. **Append the alias to the shell's profile and load it.**
    - bash / MSYS2 / Git Bash (`~/.bashrc`, which `~/.bash_profile` loads)
        ```bash
        echo "alias lg='python <path-to-lg>'" >> ~/.bashrc && source ~/.bashrc
        ```
    - PowerShell (`$PROFILE`)
        ```powershell
        Add-Content $PROFILE 'function lg { python <path-to-lg> @args }'; . $PROFILE
        ```
    - `>>` / `Add-Content` append; a single `>` would wipe the profile
    - the `source` / `. $PROFILE` part is only for the terminal already open; new terminals load the profile themselves
3. **Verify.**
    - bash: `type lg` prints `lg is aliased to 'python ...lg.py'`
    - PowerShell: `Get-Command lg` lists a function
    - then a harmless first run, e.g. `lg <tool> --version`; the agent checks the new log appeared
4. **If `lg` is still not found.**
    - the agent checks the profile itself (read-only): does it contain the alias line?
        - no: the append line never ran (only the check did); give step 2 again, or let the user add the line in an editor
        - yes: the current terminal hasn't loaded it; `source ~/.bashrc` exactly, nothing after it (a trailing `.` makes bash look for another file), or open a new terminal
    - wrong file: `echo $HOME` shows which home folder (and so which `~/.bashrc`) the shell uses; in MSYS2 it's `<msys-root>/home/<user>`, not the Windows profile

## Daily use

- <the loop>
    1. the agent hands over `lg <command> <args>`
    2. the user runs it, answers prompts as usual, closes any window it opens
    3. the user writes "done"
    4. the agent reads the newest log in `.temp/self_logs/` and reports what matters
- one `lg` per handover; chained steps go in one quoted argument (see step 1 below)
- nothing to activate: once set up, every new terminal of that shell has `lg`

## The procedure

1. **Hand over every command already wrapped.**
    - <preferred: `lg`>
        - `scripts/lg.py` in this skill's folder: Python, standard library only, same behaviour on Windows, MSYS2, Linux, macOS
        - it writes the log with start and end lines, numbers same-second runs (`-2`, `-3`), keeps the newest 10 and moves older ones to `old/`, and returns the command's exit code
        - needs the one-time "Setup" above; if `lg` isn't set up yet, run the setup first
        - then hand over: `lg <command> <args>`
            - `&&`, `|`, `;`: one quoted argument, `lg "<a> && <b>"`; it runs through the system shell (cmd.exe on Windows), so keep it to syntax both understand
            - `--term <name>` overrides the detected terminal name
        - without the alias: `python <path-to-skill>/scripts/lg.py <command>`
    - <fallback: a plain line, when Python isn't available>
    - fill in `<terminal>` and `<command>` (twice: in the header line and to run); the user copies the line as it is
    - bash, Git Bash, MSYS2 shells
        ```bash
        f=.temp/self_logs/$(date +%Y%m%d-%H%M%S)-log-<terminal>.txt; mkdir -p .temp/self_logs; { echo "# start: $(date '+%F %T')  cmd: <command>"; <command>; s=$?; echo "# end: $(date '+%F %T')  exit: $s"; } 2>&1 | tee "$f"
        ```
    - PowerShell
        ```powershell
        $f=".temp/self_logs/$(Get-Date -f yyyyMMdd-HHmmss)-log-pwsh.txt"; New-Item -ItemType Directory -Force .temp/self_logs | Out-Null; & { "# start: $(Get-Date -f 'yyyy-MM-dd HH:mm:ss')  cmd: <command>"; <command>; "# end: $(Get-Date -f 'yyyy-MM-dd HH:mm:ss')  exit: $LASTEXITCODE" } 2>&1 | Tee-Object -FilePath $f
        ```
    - why each part
        - `2>&1`: errors go into the log too
        - `tee` / `Tee-Object`: output on screen and in the file at the same time
        - the `{ ... }` / `& { ... }` group: start line, command and end line land in one file
        - `s=$?` / `$LASTEXITCODE`: the command's own exit code, which the pipe would otherwise hide
            - bash: save it in `s` straight after the command; the `$(date)` in the end line would reset `$?` to 0
    - in a `<command>` with quotes, keep the header copy simple (e.g. drop the quoted part there); the header is for reading, not for running

2. **Chained commands go inside the same group.**
    - bash: `{ echo ...; <command-1> && <command-2>; s=$?; echo ...; }`
    - PowerShell: `& { ...; <command-1>; <command-2>; ... }`
    - one log per handover, never one per sub-command

3. **Make sure the folder is ignored by git.**
    - `.temp/` must be in `.gitignore`; if it isn't, say so and suggest the line before the first run
    - the wrapper creates `.temp/self_logs/` itself

4. **Warn about interactive prompts.**
    - through a pipe, a `y/n` prompt can show up late or not at all
    - once the user has agreed to what the prompt asks, prefer the tool's own non-interactive flag (e.g. `-y`, `--yes`, `--non-interactive`)
    - otherwise tell the user: if the screen goes quiet, type the answer and press Enter once

5. **Read the newest log when the user says "done".**
    - newest file: by modified time, e.g. `ls -1t .temp/self_logs/*-log-*.txt | head -1` (same-second `-2`/`-3` names don't sort in run order)
    - check it's fresh: its name time (and `# start` line) must be from the run just asked for
        - stale or missing: say so ("the newest log is from 16:18, before your last run") and give the wrapped command again; never analyse an old run as if it were the new one
        - no `# end` line: the run was interrupted (Ctrl+C) or is still going; say which part the log covers
    - strip terminal color codes before reading (e.g. `sed 's/\x1b\[[0-9;]*[a-zA-Z]//g'`)
    - long logs: read the end first, then search for `error`, `failed`, `warning` and the step that was expected
    - report the few lines that matter, quoted, with what they mean; not the whole log
    - judge success from the content and the `exit:` value, not from the prompt coming back
    - compare with an earlier log when it helps ("same error as the 16:18 run" / "this step is new")

6. **Keep the newest 10, move the rest to `old/`.**
    - `lg` does this itself after every run
    - after a fallback-line run: if `.temp/self_logs/` holds more than 10 logs, move all but the newest 10 into `.temp/self_logs/old/`
        ```bash
        mkdir -p .temp/self_logs/old; ls -1t .temp/self_logs/*-log-*.txt | tail -n +11 | xargs -r -I{} mv {} .temp/self_logs/old/
        ```
    - a standing rule of this skill, so it needs no go-ahead each time
    - only ever move, never delete; `old/` is the user's to clear

## Rules

1. **Never log secrets.**
    - commands that print tokens, passwords or keys are given unwrapped, and the agent says why
    - if a log turns out to contain one, tell the user to delete the file
2. **Logs are scratch.**
    - never commit them, never move them into documentation
    - lessons from them go into the user's own notes, written by the user
3. **Pasting still works.**
    - if the user pastes output anyway, use it; don't insist on the file
4. **Running the command yourself stays the exception.**
    - the user's terminal is the real environment (shell, PATH, profile); the log exists so the agent can read that environment's output, not replace it
5. **Only the bundled script.**
    - `scripts/lg.py` is the one helper; no other scripts or profile functions
    - changes to it follow `code-file-header` (header, `last update`) and bump this skill's version

## Changelog
- 1.0.0 — first public version
