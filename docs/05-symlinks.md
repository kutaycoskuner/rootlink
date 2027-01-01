# 05 Skill symlinks

## What a symlink is here

- a small entry in a folder that stands for a file or folder somewhere else
- the agent opens `.claude/skills/explain-commands/SKILL.md` and reads the real file in the source of truth
- an edit through any link changes the one real file: **update once, updated everywhere**

## The way of one skill

```text
my-app/.claude/skills/explain-commands            link, made by link_skills.py
    -> <source-of-truth>/ai-workflows-shared/procedure/explain-commands  the real folder
my-app/.agents/skills/explain-commands            second link, for agents that look here
    -> the same folder
```

- agents search only the top level of their skills folder, so the categories are left out of the link
- the linker writes the final real path into the link, not the way through `_documentation`

## Run the linker

- in the **project's** folder, in any terminal

```bash
python _documentation/ai-workflows-shared/_scripts/link_skills.py update --dry-run   # only look
python _documentation/ai-workflows-shared/_scripts/link_skills.py update             # add, repair, remove stale
python _documentation/ai-workflows-shared/_scripts/link_skills.py clean              # remove all links, make them new
```

- needed after: a skill was added, renamed, moved, removed or approved; the source of truth was moved; a new machine
- **not** needed after editing a skill: the link already leads to the changed file
- or type `/update-skills`: the agent looks what is out of date and gives you the command

## What it makes in the project

| Place | Content | In git? |
|---|---|---|
| `.claude/skills/`, `.agents/skills/` | one link per skill | no |
| `.claude/agents/` | one link per agent file | no |
| `.claude/settings.json`, `.claude/hooks` | links to `ai-workflows-shared/_settings/` | no |
| `.claude/write-exceptions.json` | real file: where the agent may write through a link | no |
| `AGENTS.md` | link to `_documentation/AGENTS.md` | no |
| `CLAUDE.md`, `GEMINI.md` | real files with one line: the path of `AGENTS.md` | no |
| `input/`, `reports/`, `.linked_projects/` | empty folders | no |
| `docs/` | empty folder | yes |
| `.gitignore` | the lines for all of the above | yes |

- it only adds: real files and folders that already exist are never changed or removed

## Read its output

| Word | Meaning | To do |
|---|---|---|
| `OK` | right already | nothing |
| `WOULD ...` | what a run without `--dry-run` would do | check it |
| `LINKED`, `RELINKED` | made, or pointed to the new place | nothing |
| `REMOVED` | the skill is gone or no longer approved | nothing |
| `OVERRIDE` | a private skill replaces a shared one here | check that it is on purpose |
| `SKIP` | a real file or a link of yours is there | move it away, or `clean` for a link |
| `CONFLICT` | the same skill name twice in one folder | rename one |
| `BLOCKED` | a foreign skill isn't approved, or was changed since | [Skills from other people](08-foreign-skills.md) |

## Why only you run it

- a link widens what the agent can reach: linking a folder makes its whole content readable
- so the agent may look with `--dry-run`, and the hook blocks the real run

## Deleting links

- removing a link keeps the real folder; deleting recursively *through* it can destroy the real files
- PowerShell: `Remove-Item <link>`, without `-Recurse`; macOS, Linux: `rm <link>`, without a slash at the end

## Changes

- 2027-01-01 — first version
