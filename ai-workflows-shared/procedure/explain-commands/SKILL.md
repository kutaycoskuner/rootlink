---
name: explain-commands
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: How to hand the user commands to run themselves, explained, numbered, with the terminal, the folder and the expected result. Use whenever you give the user a command, a terminal procedure, a manual setup or a code block they might mistake for a file.
---

# Explain commands

- <purpose>
    - the user runs what the agent hands over, so they must understand it before pressing Enter
    - an unexplained command is either copied blindly or not run at all
    - a block of several commands without steps leaves unclear what comes first and what is a file
    - a step the user has to ask back about ("in another terminal, do you mean?") was not clear enough

## The rules

1. **Explain before the command, briefly.**
    - one or two lines above each command: what it does and why it's needed now
    - name the unfamiliar parts: a flag, a pipe, a variable, a sub-command
        - e.g. `$token = Read-Host "API token" -MaskInput`: asks for the token and keeps it in the variable `$token`; `-MaskInput` hides what you type
    - commands the user clearly uses daily (`cd`, `git status`) need no explanation
    - never assume a tool is known just because it's common

2. **Number the steps and say where each runs.**
    - which machine (PC / server), which terminal (PowerShell, bash over SSH, a web console) and which folder
    - say plainly that a code block is **typed into the terminal**, not saved as a file; only say "create a file" when a file is meant, with its path
    - one command or one short block per step; a block that only makes sense together stays together, explained as a whole

3. **Label the terminals when there is more than one.**
    - give each a fixed label with its job, e.g. **Terminal 1 (server)**, **Terminal 2 (client)**
    - the label stands directly above every command block, in bold; never only "in the other one" or "in the second"
    - the same label means the same terminal for the whole procedure
    - a command that keeps running (a server, a watcher, a log follower)
        - say so before it: it blocks its terminal, so leave it open and use another one for the next command
        - say how to open the other terminal, and how to stop the running command (e.g. Ctrl+C)

4. **Say what to expect after each step.**
    - the success line or output to look for, e.g. "should end with `Import successful!`"
    - with several terminals: which one shows it
    - what an error usually means, when it's likely
    - for long procedures: ask the user to report back after the first risky step before going on

5. **Leave nothing to guess.**
    - every instruction names what it acts on: the file path, the terminal label, the folder, the key to press
    - no "it", "there", "run it again" when more than one thing could be meant; repeat the name or the command
    - a step that depends on an earlier one says so, e.g. "Terminal 1 must still be running"
    - say what to send back, e.g. "paste the output of Terminal 1"

6. **Explain prompts for secrets.**
    - what is asked, where the value goes, and whether it's kept (memory of this session only, a file, the shell history)
    - how to clear it afterwards (close the window, `Remove-Variable`, `unset`)
    - never ask the user to paste a secret into the chat

7. **Offer the simpler way when there is one.**
    - a dashboard click instead of an API call, one command instead of a loop
    - say the trade-off in one line and recommend one

## Quick self-check

- [ ] Does every command have a one- or two-line explanation above it?
- [ ] Is every step numbered, with machine, terminal and folder named?
- [ ] With more than one terminal: does every block have its terminal's label above it, and is it said which commands keep running?
- [ ] Is it clear which blocks are typed and which (if any) are files?
- [ ] Does every step say what success looks like, and in which terminal?
- [ ] Could any instruction be read two ways? → name the thing
- [ ] Are secrets explained: where they go, whether they're kept, how to clear them?

## Changelog
- 1.0.0 — first public version
