---
name: fit-instead-of-scroll
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: UI rule that content slightly too big for its panel or row is scaled to fit instead of getting a tiny scrollbar. Use when you build or change a panel, card, dialog or toolbar that can overflow, see a tiny or horizontal scrollbar, or lay out formulas or rows that must stay side by side.
---

# Fit instead of scroll

- <purpose>
    - a scrollbar that moves a few pixels costs space, looks broken and hides a sliver of content behind an extra gesture
    - when the content is only a little too big, a slightly smaller size is the better trade: everything stays visible, nothing moves
    - genuinely long content still scrolls: scaling a long text down until it fits would make it unreadable

## The rules

1. **Rows that belong on one line shrink to the width; they never scroll sideways.**
    - equations, matrices or vectors side by side, a label with its value, a button bar
    - never wrap them (the meaning is in the line) and never give them a horizontal scrollbar
    - shrink the row's font until its content fits the row's width; grow it back when there is room again
    - everything inside must be sized relative to the font (em), so it scales with it
2. **A panel whose content is a little too tall scales the whole content to its height.**
    - "a little": the content needs at most about a third more than the panel has (scale ≥ 0.75)
    - scale the content as a whole, layout included, so the panel really stops overflowing
        - CSS `zoom` on the content wrapper does this (rem-sized gaps and buttons shrink too)
        - `transform: scale()` does not: the layout keeps its size and the scrollbar stays
    - fit to the panel's inner height: its height minus its padding
3. **Genuinely long content keeps a normal scrollbar.**
    - when the content needs more than the threshold allows, leave it at full size and let it scroll
    - the same panel can do both: a short case fits, a long case scrolls
4. **Never go below a readable size.**
    - a floor for the scale (e.g. 0.45 for a single row, 0.75 for a whole panel)
    - below the floor: let it scroll (panel) or cut the edge (row), and say so in the docs
5. **Re-fit whenever something changes.**
    - the panel or row is resized (window, a draggable split)
    - the content changes (values typed in, another mode chosen, a formula re-rendered)
    - observe both the box and the content (e.g. `ResizeObserver`), plus an explicit re-fit when the rendered content changes
6. **Measure at full size, then scale.**
    - reset the scale before measuring, so the decision is made on the natural size, not on a previous fit
    - leave 1-2 % of slack for rounding, or the last pixel brings the scrollbar back

- <generic example>
    - a side panel 400 px high holds a form that is 440 px tall: scale 400 / 440 = 0.91 ≥ 0.75, so it is zoomed to 0.9 and fits
    - the same panel holding a 1200 px article: 0.33 < 0.75, full size, normal scrollbar
    - an equation row `A · B = C` 300 px wide needs 360 px: its font shrinks to 83 %, still on one line

## Checks

- resize the window and drag any split narrower and wider: no scrollbar appears and disappears by a few pixels
- switch every mode or tab of the panel: each either fits or scrolls clearly, none sits just over the edge
- the long cases (descriptions, lists) still scroll at a readable size
- one-line rows never wrap and never show a horizontal scrollbar

## Changelog
- 1.0.0 — first public version
