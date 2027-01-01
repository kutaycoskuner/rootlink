# <project name>

Not filled in yet. Agent: offer the user once to fill this file from the project; until then ignore it.

<One sentence: what this project is and what it is for.>

## Where things are

| Folder or file | What it holds |
|---|---|
| `<folder>/` | <in a few words> |
| `_documentation/progress/` | the user's own logs and `_todo.md`, read only |
| `_documentation/log.md` | changelog |

## Where to go for a task

| Task | Start at |
|---|---|
| <task> | `<path>` |

## Good to know

- <what an agent can't see from the files: a command to run, a convention, a folder to leave alone>

## About this file

- it only says where things are, under about 60 lines; details belong in the files it points to, rules in the skills
- it is the only source: the real file is `_documentation/AGENTS.md`, `AGENTS.md` at the root links to it, and `CLAUDE.md` and `GEMINI.md` hold only its path; `link_skills.py` makes them, they are not in git
- agent: when a folder named here is added, moved or removed, propose the changed lines to the user
