---
name: separate-data-from-logic
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Data never sits inside logic. Icons and assets get their own files, similar items become a list, constants and texts are named in one place. Use when you write or change code with inline SVG, repeated blocks, hard-coded lists, magic numbers or mixed-in texts, or the user wants something reusable or data-driven.
---

# Separate data from logic

- <purpose>
    - code says what happens, data says with what: mixing them makes both hard to reuse, change or read
    - an icon pasted into a component can't be used anywhere else; ten copy-pasted buttons need ten edits for one change; a number buried in a function has no name
    - kept apart, data can be swapped, extended or reused without touching the logic, and the logic stays short enough to read as steps

## The rules

1. **Assets live in their asset folder, one file each.**
    - icons, illustrations, inline SVG, image markup: one file per asset in the project's folder for them (e.g. `<src>/icons/`, `<src>/assets/`)
        - look for an existing folder first; create one only if there is none, and say so
    - named after what the asset shows, not where it's used first (`icon-chevron-up`, not `icon-open-menu`), so another place can pick it up
    - markup only: no event handlers, stores, hover texts or app state inside the asset
    - a state the asset shows (on / off, a direction) comes in as a parameter (a prop), not by reading app state
    - callers can still size or style it: extra attributes pass through to the root element; colour comes from the context (e.g. `currentColor`)
    - a short comment on the first line says what it looks like
    - a short README in the folder states these conventions once
2. **Repeated items become a data list plus one renderer.**
    - toolbar buttons, menu entries, keyboard shortcuts, table columns, form options, example files: a list of plain records (id, label, icon, action, ...)
    - one loop renders or processes the list; the differences between items are fields, not copied blocks
    - adding an item = adding one record, never copying a block
    - order in the list = order on screen or in processing
    - values that depend on state (a hint that says on / off) are computed in the list, not in the renderer
3. **Constants, texts and settings are named data, not literals in logic.**
    - magic numbers, limits, timings, colours, file names, messages: named constants at the top of the file, or in their own file when shared
    - user-changeable values: in the project's config (see `tool-settings` where it applies)
    - content (sample records, example graphs, word lists): in data files (JSON, CSV, YAML), loaded by the code
4. **Logic doesn't know the data's details.**
    - functions take the data as input instead of reaching for globals or hard-coded values
    - the same logic works for a longer, shorter or different list
5. **When you touch code that mixes them, split it.**
    - an inline icon, a copy-pasted block or a buried literal in the code you change gets moved out as part of the change
    - outside what you're changing: mention it, don't refactor unasked
    - keep behaviour identical: same order, same texts, same sizes; check the result (build, tests, a look at the UI)

## Checks

- no inline `<svg>` (or other asset markup) left in components except drawing code that is the feature itself (e.g. a canvas that draws data)
- no two blocks in one file that differ only in a few values
- every number or text in logic that isn't 0, 1 or obvious from context has a name
- the asset folder's README matches how the assets are actually written

## Changelog
- 1.0.0 — first public version
