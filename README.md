<h1 align="center">
    rootlink
</h1>

<p align="center">
    An interface between you, your AI agents and your repositories:<br>
    one source of truth for docs and AI skills, linked into every project with symlinks.
    <br>
    <b>Update once, updated everywhere.</b>
</p>

<p align="right">
    <a href="https://github.com/kutaycoskuner/rootlink/actions/workflows/check.yml"><img alt="Checks" src="https://github.com/kutaycoskuner/rootlink/actions/workflows/check.yml/badge.svg" /></a>
    <img alt="Version" src="https://img.shields.io/badge/Version-0.2.0-blue" />
    <img alt="Python 3.9+" src="https://img.shields.io/badge/Python-3.9%2B-blue" />
    <img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-green" />
</p>

------------------------------------------------------------------------------------------

## For you and for your agents

The same plain Markdown files serve both sides. You read and write them as your own documentation; the agent reads them as its instructions and its memory. Together they are the interface between human and computer through which you control a repository.

| To control | You | The agent |
|---|---|---|
| how work is done | write a skill | follows it |
| where things are | keep the entry file `AGENTS.md` true | starts there |
| what comes next | write your todo list and progress notes | reads them, never changes them |
| what may be changed | approve the listed files, set the write exceptions | asks first, and a hook guards it |
| what happened | read the prompt log and the reports | writes them |

- useful without any AI too: one place for the notes, todo lists and logs of all your projects, outside their code repositories

------------------------------------------------------------------------------------------

## What it does

- **One source of truth.** Skills and notes exist once, in this repository. The projects hold links to them, never copies.
- **Update once, updated everywhere.** Change a skill, and every connected project has the change at once: no copying, no syncing.
- **Three kinds of skills, kept apart**
    - `ai-workflows-shared/`: for all projects
    - `ai-workflows-private/`: for one project
    - `ai-workflows-outer/`: written by others, linked only after a scan and your approval
- **Your notes stay out of the code repository.** Logs, prompts and todo lists live in the source of truth and only appear in the project.
- **Safety rules with a guard.** In Claude Code a hook blocks writes outside the project, also when the agent overlooks the rule.

------------------------------------------------------------------------------------------

## Folders

```text
rootlink/
├─ ai-workflows-shared/           # skills for every project
│  ├─ safeguards/                 # file access, git, secrets, foreign skills
│  ├─ procedure/                  # how recurring work is done
│  ├─ _optional/                  # 23 more skills and the squad agents, not linked until you move them out
│  ├─ _scripts/                   # link_skills.py, the linker
│  ├─ _settings/                  # the guard hook for Claude Code
│  └─ _templates/                 # blanks for a skill and a project's entry file
├─ projects/
│  └─ _blank/                     # copied for every project you connect
│     ├─ ai-workflows-private/    # skills for this project only
│     ├─ ai-workflows-outer/      # skills from other people: incoming/, approved/
│     └─ ...                      # progress, prompts, reports, log
├─ tools/                         # bind_project.py, check_personal.py, check_repo.py
└─ docs/                          # the guides
```

------------------------------------------------------------------------------------------

## Quick start

- **Python 3.9+**: [Install Python](https://www.python.org/downloads/); `python --version` must work in your terminal
- **Git**: [Install Git](https://git-scm.com/downloads)
- **Symlink rights**, Windows only: turn on Developer Mode in the Windows settings

```bash
# 1. Get your own PRIVATE copy: "Use this template" on GitHub, visibility Private, any name; then clone it
git clone https://github.com/<you>/source-of-truth.git
cd source-of-truth

# 2. Connect a project: preview, then do it
python tools/bind_project.py --run --project ../my-app --dry-run
python tools/bind_project.py --run --project ../my-app

# 3. Link the skills, from the project's folder: preview, then do it
cd ../my-app
python _documentation/ai-workflows-shared/_scripts/link_skills.py update --dry-run
python _documentation/ai-workflows-shared/_scripts/link_skills.py update
```

- start a new agent session in `my-app` and ask "which skills do you have?"
- your copy will hold your notes, so keep it private; a GitHub *fork* of a public repository can't be made private, a copy from the template can
- each step explained: [docs/02-quick-start.md](docs/02-quick-start.md)

------------------------------------------------------------------------------------------

## Documentation

- [Index of all guides](docs/README.md)
    - [How it works](docs/01-how-it-works.md)
        - [An interface for you and the agent](docs/01-how-it-works.md#an-interface-for-you-and-the-agent)
    - [Connect a project](docs/03-connect-a-project.md)
    - [Use the skills](docs/04-use-skills.md)
    - [Skill symlinks](docs/05-symlinks.md)
    - [Source of truth](docs/06-source-of-truth.md)

------------------------------------------------------------------------------------------

## License

[MIT](LICENSE)
