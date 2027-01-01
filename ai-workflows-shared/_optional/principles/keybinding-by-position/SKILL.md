---
name: keybinding-by-position
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Shortcuts on symbol keys are bound to the key's position, and shown as printed on the user's keyboard layout. Use when you add, change or review a keyboard shortcut, or the user says one doesn't work, is hard to reach or is shown wrong on their keyboard (e.g. Turkish, German).
---

# Keybinding by position

- <purpose>
    - a shortcut should be as easy to press on every keyboard as on the one it was designed on
    - the failure this prevents
        - a shortcut on `[` works with one key on a US keyboard, but needs AltGr on Turkish or German, or does nothing
        - the menu shows a character the user can't find on their keyboard

## The contract

1. **Decide per shortcut: position or letter.**

    | | Position | Letter |
    |---|---|---|
    | For | symbol keys, pairs of neighbouring keys, keys chosen for where they are | letters that stand for a word |
    | Examples | `[` / `]` (less / more), `/` (help), `WASD` (movement) | `P` (pen), `Ctrl+S` (save), `Ctrl+C` (copy) |
    | On another layout | same place, other character | same character, maybe another place |

    - digits usually stay characters; where the digit row needs Shift (e.g. French), bind it by position too
    - shortcuts the system or toolkit defines (copy, undo, zoom) stay as they are

2. **Name the position by its US key.**
    - code and docs say "the key at the US `[` position"; it is the one fixed reference
    - e.g. Turkish Q has `Ğ` `Ü` at the US `[` `]` and `.` at the US `/`

3. **One lookup for the whole program.**
    - one module answers "what does the active layout have at this position?"; shortcuts, menus and lists all ask it
    - ask the system where possible, instead of a table per language
        - Windows: scan code -> virtual key -> character, for the active layout
        - browser: `event.code` (position) for handling, `navigator.keyboard.getLayoutMap()` for the label where supported
        - games and toolkits: the scan code or physical key, not the key symbol
    - where the system can't be asked: a small table for the layouts that matter, US for the rest; say so in the docs

4. **Show what is printed on the user's keyboard.**
    - menus, tooltips, hints and shortcut lists show the active layout's character, never a hard-coded one
    - they update when the user switches the layout while the program runs
    - docs name the US key and the position, with one other layout as an example

5. **Handle the keys that can't be used.**
    - the key is already taken by another shortcut on that layout: keep the US character for this action
        - e.g. `Ctrl+]` becomes `Ctrl++` on a German keyboard, which is zoom
    - a dead key (it only adds an accent to the next letter): keep the US character
    - check for both in code, not only for the layouts you know

6. **Always offer a way without the key.**
    - every such action also has a button or menu entry, for layouts where even the fallback is hard to press

7. **Typing comes first.**
    - while a text field or an inline text is active, these keys type their character and trigger nothing
    - AltGr arrives as Ctrl+Alt on Windows: don't treat a typed character as a Ctrl shortcut

8. **Test on US and at least one other layout.**
    - start with the other layout active: the key works, the labels match the keyboard
    - switch the layout while the program runs: both change
    - type the same characters into a text field: nothing is triggered

## Quick self-check

- [ ] Is every shortcut on a symbol key bound to a position, and every word shortcut to its letter?
- [ ] Does all code ask the same lookup, with no layout logic elsewhere?
- [ ] Does every place that names the key show the active layout's character, also after a switch?
- [ ] What happens when the key is taken or dead on that layout?
- [ ] Is there a button or menu entry for the same action?
- [ ] Do the keys still type while text is being entered?
- [ ] Was it tried on US and one other layout?

## Changelog
- 1.0.0 — first public version
