---
name: themed-ui-consistency
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Checklist that keeps every part of a UI consistent across switchable styles and colour schemes (light, dark, decorative). Use when you add or change a page, component, popup, form field or style in a themed project, or the user says something looks off or doesn't match in one style.
---

# Themed UI consistency

- <purpose>
    - a UI with switchable styles or schemes is only as consistent as its least careful element
    - one element that keeps the browser's look, a hard-coded colour or its own font breaks the whole style
    - this checklist is run for every new or changed element, before it counts as done

## Checklist

1. **Colours, fonts, radii and shadows only through variables.**
    - never a hard-coded colour, font family, border radius or shadow in a component
    - use the style's variables (e.g. `var(--col)`, `var(--bg-1)`, `var(--ui-font)`), with the plain style's value as fallback where a style adds a variable only it defines
        - e.g. `border-radius: var(--sketch-radius, var(--border-radius))`
    - a value the styles need to differ on, but which has no variable yet: add the variable, don't branch in the component

2. **Boxes, tabs, fields and headings through the style's hooks.**
    - every boxed element (card, panel, chip-like link, popup) gets the style's box hook; every tab its tab hook; every heading with an ornament its heading hook
        - the project's styles doc lists the hooks; if there is none, write one
    - a hook does nothing in the plain style, so adding it never changes the plain look
    - an element that can't hold children (`<input>`, `<select>`, `<img>`) can't hold a drawn frame: wrap it, and make the field see-through inside the wrapper

3. **No browser-drawn popups.**
    - the browser draws these itself, in its own colours and system font, and CSS can't reach them reliably
        - a `<select>`'s open list, `<datalist>`, date / time / colour pickers, `title` tooltips, `alert` / `confirm` / `prompt`
    - use the project's components instead (a dropdown, a tooltip, a dialog); write one if it's missing, reusable, with keyboard support and ARIA roles
    - replace every instance in the project, not only the one that was noticed

4. **Scroll inside, not the frame.**
    - a box whose frame is drawn inside it scrolls an inner element, or the drawing scrolls away with the content
    - scrollbars are themed (thin, in the style's ink colour, no grey track) for every browser engine
        - Firefox: `scrollbar-width`, `scrollbar-color`; Chromium / WebKit: `::-webkit-scrollbar*`
    - leave room so content never runs under a scrollbar (padding on the scrolling side)

5. **Ornaments stand in the middle.**
    - symmetric ornaments (a divider with a centre mark, a flourish) are centred, together with the heading they belong to
    - a left-aligned ornament reads as a mistake

6. **Every style times every scheme.**
    - look at the element in each style in light and in dark, closed and open, hovered, focused, disabled and invalid
    - check stacking: an open popup must cover what comes after it on the page (a box that is its own stacking context needs to be raised while its popup is open)
    - check the keyboard: everything a pointer can do, keys can do

7. **Docs follow.**
    - a new hook, component or variable goes into the project's styles doc in the same change
    - a method tried and dropped goes into its "considered" list with the reason, so it isn't tried again

## Quick self-check

- [ ] No hard-coded colour, font, radius or shadow in what I wrote?
- [ ] Boxes, tabs, headings use the hooks; fields without children are wrapped?
- [ ] No native select list, picker, tooltip or alert left anywhere in the project?
- [ ] Drawn frames don't scroll; scrollbars themed; content clear of them?
- [ ] Ornaments centred?
- [ ] Looked at in every style x scheme, in every state, with the keyboard?
- [ ] Styles doc updated?

## Changelog
- 1.0.0 — first public version
