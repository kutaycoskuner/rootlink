# 10 Customize

## Things to set once

| What | Where |
|---|---|
| your name in new skills and file headers | taken from `git config user.name` by the agent |
| screenshot folder (`visual`) | `SOURCE` in `scripts/visual.py` of the skill |
| blank project folder | `projects/_blank/` |
| blank entry file | `ai-workflows-shared/_templates/AGENTS.md` |
| folders the linker makes | `ROOT_FOLDERS` in `link_skills.py` |
| ignore lines it adds | `GITIGNORE_ENTRIES` in `link_skills.py` |
| standard write exceptions | `WRITE_EXCEPTIONS` in `link_skills.py` |

## Loosen or tighten a rule

- for one project: a private skill with the same name replaces the shared one
- for all: change the shared skill, with a changelog line
- the hook is separate: a changed skill doesn't change what the hook blocks

## Another agent

- it reads `.agents/skills/` or `AGENTS.md`: nothing to do
- another skills folder: give it to the linker, along with the standard ones
    ```bash
    python _documentation/ai-workflows-shared/_scripts/link_skills.py update --targets .claude/skills .agents/skills <folder>/skills
    ```
- another entry file name: add it to `ENTRY_POINTERS` in `link_skills.py`, with the text that agent uses to import a file

## Other names and places

- the folder names `_documentation`, `ai-workflows-shared`, `-private` and `-outer` are used by linker, hook and skills; rename them only everywhere at once
- the source-of-truth repository may have any name and place; after moving it, run `bind_project.py` and the linker again
    - links to the old place have to be deleted first: the tool reports them instead of replacing them

## Checks

- `.github/workflows/check.yml` runs on every push and pull request of a public repository
    - `tools/check_repo.py`: links between the guides, skill frontmatter, scripts
    - `tools/check_personal.py`: personal data and common token shapes
    - the quick start with real links, on Windows, macOS and Linux
- private repository: the runs are skipped, because your copy holds your notes and runs cost minutes; start them by hand under Actions, where the personal check is left out
- the same two scripts run on your computer, in the folder of the source of truth
    ```bash
    python tools/check_repo.py --run
    python tools/check_personal.py --run
    ```

## Get updates from rootlink

- a repository made from the template has no common history with it, so a normal merge isn't possible
- compare and take over what you want, in the folder of your source of truth
    ```bash
    git remote add rootlink https://github.com/<owner>/rootlink.git
    git fetch rootlink
    git diff HEAD rootlink/<branch> -- ai-workflows-shared
    git checkout rootlink/<branch> -- ai-workflows-shared/procedure/explain-commands
    ```
    - the last line replaces your version of that folder: commit your own changes first
- own changes to shared skills: note them in the skill's changelog, so they are seen when you compare

## Changes

- 2027-01-01 — first version
