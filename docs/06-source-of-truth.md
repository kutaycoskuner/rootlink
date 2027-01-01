# 06 Source of truth

**Update once, updated everywhere.** Every fact lives in exactly one file. Everything else links to it or holds only its path.

## Two levels

| Level | The source of truth | Reaches |
|---|---|---|
| across projects | your private rootlink repository | every connected project, through symlinks |
| inside one project | the one file that owns a fact, see below | every other file, through a link or path |

## What happens on an update

| You change | Seen where | Still to do |
|---|---|---|
| the text of a shared skill | every project on this machine, at once | start a new agent session |
| a private skill | its project, at once | start a new agent session |
| the guard hook or its settings | every project that uses the shared settings | start a new agent session |
| a skill is added, renamed, moved or deleted | nowhere yet | run the linker in each project |
| an approved foreign skill | its link is removed at the next linker run | scan and approve it again |
| anything, and you have a second machine | there, after commit, push and pull | |

- a skill copied by hand into a project is cut off from all this: link it, or make it a private skill on purpose

## Why

- two copies of a rule drift apart, and an agent follows whichever it reads first
- with one source, a correction counts everywhere at once, and "which one is right?" never comes up

## What lives where

| Fact | The one source | Everything else |
|---|---|---|
| how a kind of work is done, in all projects | `ai-workflows-shared/<category>/<skill>/SKILL.md` | links in `.claude/skills/`, `.agents/skills/` |
| how it is done in this project only | `ai-workflows-private/<skill>/SKILL.md` | the same links |
| where things are in the project | `_documentation/AGENTS.md` | link `AGENTS.md`; `CLAUDE.md` and `GEMINI.md` hold its path |
| how to use the project | `README.md` and `docs/` in the code repository | the entry file points there |
| how one code file works, what it needs | its header | the docs link to it |
| what changed, and when | `_documentation/log.md` | badge and manifests take the version from it |
| what is planned | `_documentation/progress/_todo.md` | |
| what you asked for | `_documentation/prompts/<YYYYMM>-prompts.md` | |
| where the agent may write through a link | `.claude/write-exceptions.json` | the hook reads it, no skill keeps a copy |
| which foreign files were approved | `ai-workflows-outer/approved.json` | the linker compares checksums with it |

## The entry file

```text
CLAUDE.md   text: @AGENTS.md   ─┐
GEMINI.md   text: @./AGENTS.md ─┴─> AGENTS.md ──link──> _documentation/AGENTS.md   <- edit only this one
```

- different agents look for different file names, so each name gets a file that only says where to read
- why text and not more links: the agent's import line is enough, and a glance at the file shows that nothing is to be edited there
- it says *where* things are, in under about 60 lines; details stay in the files it points to
- the linker makes it once from `ai-workflows-shared/_templates/AGENTS.md` and never changes it afterwards

## Who may change what

| Source | You | The agent |
|---|---|---|
| shared and private skills | yes | after your yes, per file |
| `_documentation/AGENTS.md` | yes | proposes lines, writes after your yes |
| `progress/`, `log.md` and your other notes | yes | never; shows the text in the chat |
| `prompts/<YYYYMM>-prompts.md` | yes | appends without asking |
| `ai-reports/` | yes | when you ask for a report |
| `README.md`, `docs/`, code | yes | after your yes, from a numbered list |
| files that are only links or paths | no need | no |

## When two sources disagree

1. a safeguard beats every other skill
2. a private skill beats the shared one of the same name
3. the code beats the docs about it: correct the docs in the same change
4. a stated fact in the source beats the chat's memory of it: read the file again

## Keeping it that way

- found the same rule twice: keep it in the more general place, link from the other
- a skill names another skill instead of repeating it
- something generated says so and is never edited by hand
- after moving folders, do the walk test from `documentation-update`: can someone with no memory of the project find everything, starting at the entry file?

## Changes

- 2027-01-01 — first version
