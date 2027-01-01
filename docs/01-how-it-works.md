# 01 How it works

Agents look for skills inside the project. rootlink keeps the real files in one place, the **source of truth**, and puts links where the agents look.

## The idea: update once, updated everywhere

- every skill and note exists once; the projects hold links, never copies
- a link always shows the current file, so there is nothing to copy, sync or forget
    - e.g. 10 projects, one corrected rule: 1 edit instead of 10, and no project is left with the old rule
- it works in both directions: a skill improved while working in one project is improved in all of them
- the price: a mistake is everywhere at once too; the source of truth is a git repository, so you can go back
- the same principle inside a project, fact by fact: [Source of truth](06-source-of-truth.md)

## The picture

```mermaid
flowchart LR
    subgraph source["source of truth (your private repository)"]
        shared["ai-workflows-shared/<br>skills, linker, hook"]
        folder["projects/my-app/<br>notes, private skills"]
        folder -- "ai-workflows-shared" --> shared
    end
    subgraph project["my-app/ (code repository)"]
        docs["_documentation"]
        claude[".claude/skills/<br>.agents/skills/"]
    end
    docs -- "link" --> folder
    claude -- "one link per skill" --> shared
    claude -- "one link per skill" --> folder
```

- **Source of truth**
    - your private copy of this repository
    - `ai-workflows-shared/`: the skills for all projects
    - `projects/<name>/`: everything that belongs to one project but not in its code repository
- **Project**
    - `_documentation`: one link to its folder in the source of truth
    - `.claude/skills/`, `.agents/skills/`: one link per skill, made by the linker
    - all of these are gitignored, so the code repository shows nothing of it

## An interface for you and the agent

- the repository is controlled through text files that a person and an agent can both read
- **you to the agent**
    - skills: how work is done
    - `AGENTS.md`: where things are
    - `progress/` and `_todo.md`: what you are working on, and what comes next
    - `input/`: material for the current task
    - your approval and `write-exceptions.json`: what may be changed
- **the agent to you**
    - numbered lists of planned changes, before it writes
    - `prompts/`: what you asked for, and when
    - `ai-reports/`: what it did, when you ask for a report
- **without an agent** the same folder is your own documentation: notes, todo list, changelog
- why plain files and not an app: they open in any editor, git keeps their history, and another agent can take over tomorrow
- who may change which file: [Source of truth](06-source-of-truth.md#who-may-change-what)

## Who makes what

| Tool | Runs | Makes |
|---|---|---|
| `tools/bind_project.py` | once per project | the project's folder in the source of truth, and the two links that connect it |
| `link_skills.py` | after a skill was added, moved or removed | the links to single skills, agents, hook and settings; standard folders; ignore lines; the entry file |
| you | | every symlink: the agent is not allowed to run either tool without `--dry-run` |

## Shared, private, outer

| Kind | In the project it is at | For | On the same name |
|---|---|---|---|
| shared | `_documentation/ai-workflows-shared/<category>/<skill>/` | every project | |
| private | `_documentation/ai-workflows-private/<skill>/` | this project | replaces the shared one here (`OVERRIDE`) |
| outer | `_documentation/ai-workflows-outer/approved/<skill>/` | skills by other people | never replaces yours (`BLOCKED`) |

## What is in a project's folder

- `AGENTS.md`: the entry file, which tells an agent where things are; made by the linker
- `ai-workflows-private/`, `ai-workflows-outer/`: see above
- `progress/`: your own logs and `_todo.md`; agents only read them
- `prompts/`: every prompt you gave, by month, written by the agent (`process-log`)
- `ai-reports/`: reports you asked an agent to write
- `log.md`: the project's changelog

## Why symlinks

| Way | Cost |
|---|---|
| copy the skills into each project | every change must be made in every project; the copies drift apart |
| git submodule | each project pins a commit and needs an update commit per skill change; your setup is visible in the code repository |
| global skill folder of the agent | no private skills per project, no override, every skill in every project |
| **symlinks** | an edit counts everywhere at once; needs symlink rights, and the links must be made on each machine |

- one or two projects that share nothing: plain skill folders in the project are good enough

## Changes

- 2027-01-01 — first version
