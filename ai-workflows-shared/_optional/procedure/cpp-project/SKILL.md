---
name: cpp-project
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: How C++ projects are set up, built and formatted (xmake, packages, clang-format on changed lines only). Use when you create or change a C++ project, add a source file, library or compiler flag, edit xmake.lua, CMakeLists.txt or .clang-format, or the user asks how the build works.
---

# C++ projects

- <purpose>
    - every C++ project is built, formatted and scripted the same way, so switching between them costs nothing
    - diffs show logic, not whitespace, and a clean machine can always build the project

## Build

1. **One build file is the only source of truth.**
    - new projects: `xmake.lua` in the project root
    - existing projects: keep the build system they have; propose a switch, don't make it unasked
    - editor files (solutions, `compile_commands.json`) are generated from it, never edited by hand, and gitignored
2. **A replaced build moves to `legacy/`.**
    - see `legacy-code`; list what wasn't carried over
    - never update two build files side by side
3. **Read the build file before adding a file, flag or define.**
    - sources matched by a pattern (`source/**.cpp`): a new file needs no change
    - sources listed one by one: add the new file there
4. **Settings belong to the target that needs them.**
    - includes, defines and packages inside its `target(...)`; only the language version and the modes are project-wide
    - an include folder that users of a library need too: `{public = true}`
5. **Comment why, not what.**
    - e.g. which header forces a dependency, why a path uses forward slashes

## Libraries

1. **Order of preference.**
    - a package of the build tool (`add_requires`)
    - a git submodule, when the project needs the source or an exact commit
    - a copy in `libs/`, for generated or header-only code
2. **Third-party code is never edited or formatted.**
    - a needed change goes into a wrapper in the project's own code
3. **A new library is the user's decision.**
    - say what it is for, its license, and what doing without it would take

## Formatting

1. **`.clang-format` in the project root decides, nobody else.**
    - base style LLVM; a new project starts with

        ```yaml
        BasedOnStyle: LLVM
        IndentWidth: 4
        ColumnLimit: 120
        BreakBeforeBraces: Allman
        PointerAlignment: Left
        DerivePointerAlignment: false
        UseTab: Never
        ```

    - an existing file is followed as it is; a changed setting needs the user's go-ahead
2. **Format only new and changed lines.**
    - new file: `clang-format -i <file>`
    - existing file: `git clang-format` on staged changes, or format on save limited to modified lines
    - staging is the user's step where `no-commit-no-push` applies; the agent formats just its own lines with `clang-format -i --lines=<first>:<last> <file>`
3. **Never mix formatting with logic changes.**
    - formatting a whole existing file or project: only when the user asks, as its own commit
4. **Protect hand-aligned data.**
    - tables, matrices, vertex arrays: `// clang-format off` and `// clang-format on` around them
5. **Watch the include order.**
    - `SortIncludes` can reorder headers that depend on order (e.g. a function loader before a window library)
    - separate such groups with a blank line, and build after formatting

## Scripts

1. **Build steps are tasks of the build tool.**
    - build all modes, pack, clean, generate: a `task(...)` in `xmake.lua`
    - no new `.bat` or `.sh` files around the build
2. **Everything else is Python, in `scripts/`.**
    - e.g. bulk renaming, naming checks, code generation
    - follows `code-file-header`, `no-args-usage-guide` and `tool-settings`
3. **A script that changes source files has a `--dry-run`.**
    - run it on a clean git state, so the change can be reviewed and undone
4. **CI runs the same commands as the developer.**
    - a step that only exists in CI can't be reproduced locally

## Before work counts as done

1. **Build debug and release.**
    - why both: optimization exposes uninitialized values, and `assert` may be compiled out
    - no build possible (tool missing, no permission): say so, never report it as working
2. **Read the warnings.**
    - new ones are fixed or reported
3. **Run it when the change can be seen or tested.**
    - a passing build says nothing about the output
4. **Look at the diff.**
    - no unrelated formatting, no generated files
5. **Update the docs.**
    - changed commands, options or dependencies: see `documentation-update`

## Changelog
- 1.0.0 — first public version
