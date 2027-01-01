---
name: legacy-code
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: What to do with old or replaced code, whether git keeps it or it moves to legacy/. Use when you are about to delete, overwrite or rename old code, find files like old_main.py or *.bak, migrate a tool to a template, or the user asks what to do with old code.
---

# Legacy code

- <purpose>
    - old code is a record of what a tool could do and how it did it
    - deleting it silently loses features nobody wrote down; keeping it next to the live code makes it look current
    - `legacy/` keeps it reachable, clearly marked as not in use

## Decide first: git or `legacy/`?

1. **The new code covers everything the old code did → let git keep it.**
    - proven by a before/after comparison (identical logs/outputs, see `clean-main-entrypoint`)
    - rewrite or replace the file in place; git history is the archive
    - don't create a copy: an identical old version adds nothing but noise
    - **only for committed files**: check `git ls-files <file>` first
        - an untracked file (e.g. one the user just dropped in as a second version to merge) has no git copy; deleting it loses it for good
        - say so before deleting, and offer: the user commits it first (then rule 1 applies), it moves to `legacy/` (rule 2), or it is deleted knowingly
2. **The old code does something the new code doesn't → move it to `legacy/`.**
    - features, modes or options that were dropped, intentionally or not
    - a different approach that may be worth coming back to
    - unsure which case applies → treat it as this one, and say so to the user

## How `legacy/` works

1. **One `legacy/` folder per tool**, beside its entry point (`<tool>/legacy/`).
    - created only when the first file goes there; the project template doesn't ship one
    - committed to git, unlike `example/output/` or `config.yaml`
2. **Move, don't copy or retype.**
    - `git mv <tool>/<old>.py <tool>/legacy/<old>.py` keeps the file's history
    - already deleted but not committed: restore the last committed version byte for byte (`git show HEAD:<path> > <tool>/legacy/<name>`)
    - keep the original file name; when a second file of the same name arrives, add the date it was superseded: `main_<YYYYMMDD>.py`
3. **Frozen: never run, imported or maintained.**
    - nothing outside `legacy/` imports from it; it isn't in the usage guide, the CLI or the tool's tests
    - its dependencies aren't kept in `requirements.txt`; it may no longer run, and that's fine
    - no header retrofits or reformatting (`code-file-header` excludes `legacy/`), so it stays exactly as it was
4. **Documented in `legacy/README.md`.** One table row per file:
    - what it was
    - when and by which commit it was superseded
    - what replaced it
    - **what wasn't carried over**: the list a later task starts from when porting a feature back
    - a dated `## Changes` log, one line per file added or removed
5. **Mentioned in the tool's README.**
    - one line in the `Folders` tree: `legacy/  # Superseded code, kept for reference only; see legacy/README.md`
6. **Deleted only by the user.**
    - removing a file from `legacy/` is the user's decision, never part of a cleanup
    - porting a feature back to the live code doesn't delete the legacy file; update its "not carried over" entry instead

## When migrating a tool to the project template

- record a baseline of the old entry point first (`clean-main-entrypoint`)
- after the migration, compare: identical → git keeps the old version (rule 1); something lost → the old file goes to `legacy/` (rule 2)
- leftover files like `old_*.py`, `*_old.py`, `*_backup.py`, `*.bak` in the tool folder go through the same decision, one by one, with the user

## Quick self-check

- [ ] Before deleting or overwriting old code: does the new code cover everything it did, and can I show it?
- [ ] Is it committed? If not, did I tell the user git has no copy before deleting it?
- [ ] Did I move with `git mv` (or restore byte for byte), not retype or copy?
- [ ] Does `legacy/README.md` say what wasn't carried over?
- [ ] Does nothing outside `legacy/` import or run it?

## Changelog
- 1.0.0 — first public version
