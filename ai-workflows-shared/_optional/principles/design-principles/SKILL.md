---
name: design-principles
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: The design attitude for code, with one source of truth, one job per module, low coupling and SOLID used with sense. Use when you create a module, function, class, endpoint or component, restructure or refactor, review a design, or decide where logic or a value belongs, even for small changes.
---

# Design principles

- <purpose>
    - code is read and changed far more often than it is written; these principles keep a change in one place and keep each piece understandable on its own
    - they are an attitude, not a ceremony: apply them in proportion to the code's size and lifetime

## The principles

1. **Single source of truth.**
    - every fact -- a value, a rule, a list, a mapping, a schema, a piece of logic -- is defined in exactly one place; everything else reads it from there
    - derived things are generated from the source and say so (a generated file, a computed value); nobody edits them by hand
    - two places computing the same thing is a bug waiting to happen: move the logic into one module and call it from both
    - <example>
        - a report file built from notes, and an API showing the same numbers: one module computes them, the script and the API both call it -- the file is regenerated, never edited
2. **Separation of responsibilities.**
    - each module, class, function and file has one job you can state in one sentence without "and"
    - reading input, deciding, and writing output are separate steps: I/O and side effects at the edges, pure logic in the middle -- the middle is then easy to test and reuse
    - a function that fetches, parses, scores and saves is four functions
    - configuration, data and code are separate kinds of things (see `separate-data-from-logic`)
3. **High cohesion, low coupling.**
    - things that change together live together; things that change for different reasons live apart
    - modules talk through small, explicit interfaces (function arguments, return values, a defined data shape) -- not through each other's internals, shared globals or file layouts they don't own
    - a change in one module should rarely force a change in another; when it does, the boundary is probably wrong
4. **SOLID, applied pragmatically.**
    - **S**ingle responsibility: as in rule 2
    - **O**pen/closed: extend by adding, not by editing -- a new variant registers itself or is one more entry in a list, instead of new branches spread across existing files
    - **L**iskov substitution: implementations of the same interface are interchangeable -- any source, sink or adapter can replace another without the caller knowing
    - **I**nterface segregation: small interfaces that ask only for what's used; no base class with methods half its children leave empty
    - **D**ependency inversion: high-level logic depends on abstractions it defines (a `Source`, a `Store`), concrete implementations plug in -- the pipeline knows "a source", not a specific vendor
    - <when it's overkill>
        - a short script, a one-off migration, a prototype: plain functions in one file are fine -- add interfaces when a second implementation actually appears, not in advance
        - no abstraction with a single implementation "for later"; no inheritance where a function or a data record does the job
5. **Data separate from logic.**
    - covered by the `separate-data-from-logic` skill (assets, lists, constants, config) -- apply it alongside these principles

## Applying them

1. **New code: fully.**
    - before writing, name the pieces and their one job each; decide where every value and rule will live
2. **Code you change: within the change.**
    - leave what you touch better: split the function you're editing, move the duplicated rule you're changing into one place
    - outside the change: mention what you noticed, don't refactor unasked
3. **Keep behaviour identical when restructuring.**
    - same inputs, same outputs; compare before and after (tests, a diff of generated output, a run) and say how it was checked
4. **Explain the structure in one or two lines** when you add a module: what it owns, who calls it

## Checks before calling code done

- is any value, rule or piece of logic defined in more than one place?
- can every new function's and module's job be said in one sentence?
- is I/O (files, network, database, printing) kept out of the logic that decides things?
- would adding another variant (a source, a format, a board) mean adding code, or editing several existing places?
- does any module reach into another's internals or a global it doesn't own?
- is there an abstraction with only one implementation that isn't needed yet?

## Changelog
- 1.0.0 — first public version
