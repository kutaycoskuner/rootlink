---
name: inform-and-confirm-each-step
version: 1.0.0
author: rootlink contributors
ai-contributors: unknown (up to 1.0.1), Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Report the real output after every step and ask before every consequential one, never fall back silently, and make programs say what they left out. Use when you run a setup, diagnosis or build step by step, and when you write code with a fallback, auto-detection or install path.
---

# Inform and confirm at each step

- <purpose>
    - a procedure is only reproducible if its user knows what actually happened at each step
    - the failure this prevents
        - a dependency isn't found
        - the code quietly takes a weaker path
        - results differ from other machines, and nobody is told
    - applies to you as the agent and to the code you write

- <reference>
    - the project's template (e.g. `_template/main.py`) shows the pattern in code
        - `ensure_config()` asks before creating `config.yaml`; on "no" or without a terminal it says what it does instead (reads the example for this run) and writes nothing
        - an invalid setting stops with a message naming the value and the valid choices, never a silent default

## The contract

1. **Report every action's output.**
    - after each command or check, tell the user
        - what was run
        - what it returned: relevant output, exit code, found path or version
        - what that means for the next step
    - never report "done" or "looks fine" without the output behind it
    - never run the next action before reporting the last one

2. **Ask before every consequential step.** Stop and ask when the next step would:
    - install or download something (pip package, addon, git clone, venv creation)
    - use a path you guessed, auto-detected in an unexpected place, or were given
    - save something into config (`config.yaml`, `.env`)
    - continue although a version differs from the pinned one (`requirements.txt` or the project's environment reference)
    - **fall back** to a weaker path (another library, a reduced output, "no output at all")
    - how to ask
        - one clear question with the options and your recommendation
        - never bundle a consequential step into an unrelated approval

3. **When something is missing, offer instead of giving up.**
    - offer to install it (show the exact commands first)
    - let the user give a path
    - offer the fallback
    - or abort
    - the fallback is one option among several, never the default that happens silently

4. **On a version mismatch, inform first.**
    - name both versions (found vs. reference) and what could differ as a result
    - then ask whether to continue

5. **No terminal means no silent answer.**
    - code that can't ask (stdin isn't a TTY, CI) aborts with a clear message
    - unless the user explicitly opted in (e.g. a `--yes` flag)
        - then it may accept mismatches and fallbacks
        - but never install or save anything on its own

6. **Keep the interaction going.**
    - after each answer, carry on with the next step and report again
    - until the procedure is finished or the user stops
    - don't go quiet after one question or batch several unreported steps together

## Applying it to code

When code you write has a fallback, auto-detection, or install path:

- print each finding and each subprocess's command, output and exit code
- route every fallback through one confirmation function (e.g. `confirm_fallback()`)
    - not a print that announces the fallback and carries on
- compare detected versions against the pinned reference and ask on a mismatch

## Output that hides nothing

The same rule for what a program shows its user: everything it left out, skipped or doubted is visible in the output, so a surprising result explains itself.

1. **A filter says what it filtered.**
    - when a setting leaves things out (a date range, a pattern, a limit), the result names it and counts what it dropped
        - e.g. `2 items from 2026-10-01 to 2026-10-30 (13 outside the range skipped)`
    - an empty or low result must read as "filtered", never as "broken"
2. **Problems are collected and reported, not swallowed.**
    - every suspicious input becomes a problem with its location (file:line), a kind and the reason
    - all of them are listed at the end of the run, and written beside the results when the tool writes files
    - problems follow the same filters as the results; one that can't be placed (no readable date, unreadable file) is always reported
    - exit code 1 when there were any, so a calling script notices
    - an "ignore problems" option prints only their count and exits 0, never nothing at all
3. **Data left out as a likely mistake is noted wherever it would have counted.**
    - an input excluded as probably wrong (e.g. an implausible value) is named where the affected result appears: the summary header, each row it falls in, each sum
    - a group holding only excluded items still shows, with a 0 and the note, so the gap is visible
    - shown even when problem reporting is turned off: it changes the numbers
4. **Results last, in headed blocks.**
    - details first (listed items, problems, what was written), the results the user came for at the bottom
    - each result block starts with a clear header line (e.g. `=== TOTALS ===`) and stays together

- <as the agent>
    - sample output you show comes with the exact command that produced it, flags included
    - when the user reports different output, compare their command and their config with yours before changing code; the difference is often a setting

- <relation to `fs-access-limit`>
    - this sits alongside its per-file write approval, not instead of it
    - asking before a step is about *what happens next*
    - asking before a write is still required separately for every file

## Changelog
- 1.0.0 — first public version
