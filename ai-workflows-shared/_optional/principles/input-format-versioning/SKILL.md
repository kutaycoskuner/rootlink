---
name: input-format-versioning
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Data structures that are stored or sent carry a format version from the first day, and a chain of small upgrades keeps older ones readable. Use when you design a file format, saved record, request or config, or rename, remove, add or restructure a field in one that already exists outside the code.
---

# Input format versioning

- <purpose>
    - inputs outlive the code that wrote them
        - saved records, older clients, queued or restarted jobs, files people downloaded
    - a format change must not break them: every older input keeps working, everywhere it is used (check, preview, build, restart)
    - the way: a version number on every input, and a chain of small steps from each version to the next
        - the chain is data (or one pure function per step), not scattered `if old_name` branches
        - one migrator applies it in one place, before anything else looks at the input
    - it starts when the data structure is created, not at its first change
        - by then files are already out there without a version, and the first change has nowhere to go

## The contract

0. **A new data structure starts versioned.**
    - designing a new format (a file people keep or exchange, a saved record, a request body, a config shape): put the version in from the first file
        - `format: "<name>"` (what it is) and `version: 1`
    - set up the chain empty, with its pieces in place
        - the current-version constant, the (empty) list of steps, the migrator at the single entry, the refusal of unknown versions
        - the first real change is then only a new step, nothing to retrofit
    - keep one sample input per released version in the tests from the start (version 1's sample is the first one)

1. **Every input carries its format version.**
    - a field such as `version`; an input without it is version 1 (the format before versioning)
    - the writer (form, client, export) always writes the current version
        - its current-version constant is checked against the roadmap's in a test, so the two cannot drift
    - the reader accepts every version from 1 to current, refuses anything else with a clear message

2. **Each version change is one step in the chain.**
    - two kinds of step; pick per version
        - **declarative**: renames, moves, removals, additions, renamed models -- an entry in a roadmap file (below)
        - **code**: a structural change a field list cannot say (fields split or merged into new objects, one list becoming a tree, values computed from several old fields) -- one pure function `upgrade_<n>(input v<n-1>) -> input v<n>`, registered in order in one list
        - both kinds sit in the same chain and run through the same migrator; a code step still returns its notes
    - the roadmap: one file next to the other config (e.g. `config/<input>_versions.yaml`)
        - `current: <n>`
        - `versions: {2: {...}, 3: {...}}`: one step per version, 2..current, no gaps
    - a step lists only what changed in that version
        - `date`, `why` (the reason, for the humans reading it later)
        - `models` (or types): old name → new name, the fixed keys it implies, the field values it implies
        - `renamed`: old field → new field, value kept
        - `moved` / `behind_switch`: fields that now live elsewhere or only apply under a new switch
        - `removed`: field → why (e.g. now a fixed shop value); the value is dropped with a note
        - `added`: field → value an old input gets, when the new default would change its meaning
        - group the field rules per product or kind when the same field name means different things there
    - a released step is never edited
        - a further change is a new version, even a day later
        - otherwise inputs already converted by the old step and those converted by the new one differ

3. **One migrator applies the roadmap, before anything else.**
    - input of version `v` → step `v+1` → … → `current`, in order
    - it runs at the single entry every consumer passes (the request normaliser), so preview, check, build and restart all see the same current-version input
        - never migrate in only one consumer (e.g. the preview), or the others break on the same input
    - returns the converted input and a list of notes, one per change
        - the notes reach the person: e.g. the preview answer lists them, a log keeps them
        - never convert silently (`inform-and-confirm-each-step`)
    - does not change the input it was given (works on a copy)

4. **Steps keep the old result.**
    - an old input must produce what it produced before, unless the step's `why` says otherwise
        - e.g. a field that used to apply always and now sits behind a switch: if the old value differs from the new default, turn the switch on and keep the value; if it equals the default, drop it and leave the switch off
        - e.g. a merged model: the old model name maps to the new model plus the switch values that select the same underlying definition
    - prefer keeping the old storage (files, templates) and mapping onto it, over rewriting stored data in place

5. **Steps are idempotent.**
    - applying a step to an input already in the new shape changes nothing
        - an input may lose its version on the way (a restart that copies only some fields), and gets migrated again
    - check "already new" by the presence of the new field or switch, not by the version alone

## Checks before it counts as done

1. **Every former input still works**
    - a test builds one input per former variant in its old shape (version 1, or the version before the change)
    - each must pass the check, give the same target as before (same definition, same variant) and produce a preview / result
2. **Notes are present** for every converted input that changed
3. **Idempotent:** migrating the migrated input again (with its version removed) gives the same fields
4. **Writer = roadmap:** the writer's current version equals the roadmap's `current`
5. **Refusals:** version 0, a version above current, a non-integer version all fail with a message
6. **Docs:** the input's documentation names the roadmap file, the current version and what the newest step changed

- <reference>
    - in the project template, if it has one: the request normaliser that every route and worker passes is where the migrator belongs
    - a file people drop onto a page or open in a tool: the loader is the single entry -- it upgrades, then checks the current version only; the page can say "version 1 file, read as version 2" and offer the upgraded file to download
    - generic example of a code step: version 1 lists `faces` and `folds` flat; version 2 groups folds under `steps: [{step, folds: [...]}]` -- `upgrade_2` builds the groups from each fold's `step` field and keeps every value, note `"v2: 7 folds grouped into 3 steps"`
    - generic example: `{"model": "box_v3", "colour": "red"}` (version 1) → step 2 maps `box_v3` to `box` with `lid: true` and renames `colour` to `color` → `{"model": "box", "params": {"lid": true, "color": "red"}, "version": 2}`, notes `["v2: model box_v3 -> box (lid=true)", "v2: colour -> color"]`

## Changelog
- 1.0.0 — first public version
