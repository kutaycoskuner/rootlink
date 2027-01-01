---
name: add-new-skill
version: 1.0.0
author: rootlink contributors
ai-contributors: unknown (up to 1.2.0), Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: How to write or change one of the user's own skills, where its master copy lives, its layout, metadata and changelog, and how it gets linked. Use whenever the user asks to create, add, write, change or rename a skill, or asks how skills are set up here. For skills written by other people use skill-scanner.
---

# Adding a new skill

- <purpose>
    - one master copy of every skill lives in one of two trees
        - `_documentation/ai-workflows-shared/<category>/<skill>/`: skills for every project, organized by category
        - `_documentation/ai-workflows-private/<skill>/`: skills for this project only, flat
    - the agent-facing skill folders (`.claude/skills/`, `.agents/skills/`) only hold symlinks back to it, never real files
    - so every skill is single-sourced
        - edit the master copy once, every agent reading a symlinked skills folder sees it immediately
        - no copies drifting apart

## The procedure

1. **Write the skill in the shared or the private tree.**
    - shared or private
        - shared: `_documentation/ai-workflows-shared/<category>/<skill-name>/SKILL.md`
            - the skill makes sense in any project
        - private: `_documentation/ai-workflows-private/<skill-name>/SKILL.md`
            - it only fits this project (its tools, layout, domain)
        - unclear which: ask the user
        - a private skill with the same name as a shared one replaces it in this project
            - only on purpose; otherwise pick a different name
        - written by someone else: neither; it comes in through `_documentation/ai-workflows-outer/incoming/` and the `skill-scanner` skill, never copied into these trees unchecked
    - category (shared only)
        - pick an existing one (check `_documentation/ai-workflows-shared/`: e.g. `procedure/`, `safeguards/`), or create a new folder if none fits
        - it's only a folder for humans to browse; it plays no role in how the skill is found or linked
        - never start it with `_`: `_scripts/`, `_templates/` and `_optional/` are skipped by the linker
    - skill folder name
        - becomes the symlink name, so make it the short, hyphenated identifier you'd want to see in `.claude/skills/`
    - `SKILL.md`
        - YAML frontmatter with the fields from "Skill metadata" below
        - then the instructions in Markdown, in the layout from "Skill layout" below
        - a blank to start from: `ai-workflows-shared/_templates/SKILL.md`
    - write it as context-agnostic as possible, so it applies to other processes too
        - state the general principle first, in terms that make sense for another part, script or project
        - don't name the tool, product or incident that prompted the skill
        - illustrate with the project's template instead, if it has one: a `- <reference>` block pointing at the template file and function that shows the pattern (e.g. `_template/main.py`'s `ensure_config()`)
        - with no template to point at, use a short generic example ("e.g. a path key in `.env` beats the same path in `config.yaml`"), never a named tool
        - prefer placeholders (`<part>`, `<entry-point>`) over hard-coded names in commands and rules
        - don't tie the name or description to one product unless it genuinely only applies there
        - a skill that only fits the job it was written during rarely triggers again
    - start at `version: 1.0.0` with a `## Changelog` section and a one-line `1.0.0` entry
        - from the moment the skill exists, not added later at the first edit
    - write directly into `_documentation/ai-workflows-shared/` or `_documentation/ai-workflows-private/`
        - the only writable places in `_documentation/` (see `fs-access-limit` rule 8)
        - every write there still needs the user's per-file go-ahead

2. **Run the linker script to create the symlinks.**
    - from the project root; it links every shared and private skill into `.claude/skills/` and `.agents/skills/`
    - dry run first; it lists every skill found and what it would link, remove or skip
        ```powershell
        python _documentation/ai-workflows-shared/_scripts/link_skills.py update --dry-run
        ```
    - once it looks right, run again without `--dry-run`
    - `update` adds new links, repoints moved skills and removes links to deleted ones
    - `clean` removes every symlink in the targets first, then links fresh
        - for a messy target folder, or a hand-made link that `update` reports as SKIP

- <the whole contract>
    - write once in `ai-workflows-shared/<category>/` or `ai-workflows-private/`, then link
    - never create or edit a skill directly inside `.claude/skills/` or `.agents/skills/`
        - a real file there isn't a symlink, future linker runs ignore it, and it silently diverges from the master copy

## Skill layout

Skills are read by humans as well as agents, so every `SKILL.md` follows the same layout:

- `#` title, `##` sections (contract, procedure, rules, checks, changelog)
- a short `- <purpose>` block at the top instead of an intro paragraph
- each step or rule
    - a numbered item with a **bold one-line lead**
    - details as nested `-` bullets, indented 4 spaces per level
    - one fact per bullet, short phrases rather than paragraphs
- angle-bracket labels (`- <section>`) to group loose bullets
- code blocks and examples indented under the bullet they belong to
- no hard line wrapping; let the editor wrap
- the frontmatter `description` stays one line of at most about 350 characters
    - what the skill is for, in one sentence, then `Use when ...` with the situations and the words the user would say
    - it is how an agent finds the skill, not a summary: no rules, steps or file layouts
    - all descriptions are loaded in every session, and when they are too long together the agent gets some skills without any description
    - no `: ` or ` #` inside it: YAML reads them as a new field or a comment

## Skill metadata

Like a code file's header (see `code-file-header`, whose field meanings this mirrors), the frontmatter says who wrote the skill, which AI helped, and how current it is. Fields, in this order:

```yaml
---
name: <skill-folder-name>
version: <MAJOR.MINOR.PATCH>
author: <human author(s), comma-separated>
ai-contributors: <AI model(s) that wrote or edited it, comma-separated: "<model name> (<model id>)">
last-update: <YYYY-MM-DD>
description: <what the skill is and when to use it>
---
```

- `author`
    - the human(s) who asked for, directed, or edited the skill, by git user name (e.g. `Jane Doe`)
    - never an AI model
- `ai-contributors`
    - every AI model that wrote or edited the content, as exact model name plus model ID, e.g. `Claude Opus 5.5 (claude-opus-5-5)`
    - append your own entry when you edit and aren't listed yet
    - never remove entries, never guess
        - unknown older versions: `unknown (up to <last version before you>)`
        - only humans touched it: `none`
- `last-update`
    - date of the last change to the content (instructions, description, changelog)
    - today whenever you bump `version`
- `version` and `## Changelog`
    - follow "Updating an existing skill" below
- a skill that predates this convention gets the missing fields at its next update, not in a separate backfill run, unless the user asks

## Updating an existing skill

- edit the same master-copy file in place
    - no linker re-run needed unless the skill's folder name changes
- every update, however small
    - bump `version` in the frontmatter
        - major: a rule changes meaning or a fixed text changes (things others rely on)
        - minor: a rule or section is added
        - patch: wording, layout, path fixes
    - refresh `last-update` and `ai-contributors` (see "Skill metadata")
    - add a line to `## Changelog` at the bottom (create it if missing): what changed and, where it matters, why
- why it matters
    - the version/changelog is the only record of what a piece of guidance used to say
    - it answers "wait, did this always say that?" without diffing git history
- applies to every skill in this project
    - a new skill starts at `version: 1.0.0` with a one-line entry, then follows the same bump-and-log discipline

## Changelog
- 1.0.0 — first public version
