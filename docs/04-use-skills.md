# 04 Use the skills

## How a skill starts

1. **By itself.**
    - at the start of a session the agent sees only each skill's name and description
    - when your request fits a description, it loads the whole file and follows it
    - e.g. "it's done, give me a commit message" starts `commit-log-entry`
2. **By command.**
    - in Claude Code: `/<skill-name>`, with more words if it takes them, e.g. `/update-skills`
    - other agents: name it, e.g. "use the skill `explain-commands`"
3. **Through another skill.**
    - skills point to each other, e.g. `add-new-skill` sends foreign skills to `skill-scanner`

- a skill doesn't start when it should: name it once, then improve its description ([Write a skill](07-write-a-skill.md#the-description))

## A typical day

1. start a session; the agent reads `AGENTS.md`, and your prompts are logged from now on
2. drop a screenshot or PDF into `input/` and say "check input"
3. give the task; the agent shows a numbered list of files it wants to change, and you answer `1-3` or `none`
4. it checks its work and says what was really tested
5. it drafts the commit message and the log entry; **you** commit and push

## Core skills

- linked in every project

- **Safeguards**
    - `fs-access-limit`: stays inside the project, asks before writing
    - `no-commit-no-push`: git is read-only for the agent
    - `no-secrets-in-git`: no password or key reaches a repository
    - `skill-scanner`: checks skills by other people before they are linked
- **Procedure**
    - `add-new-skill`: how your own skills are written and changed
    - `update-skills`: checks the links, hands you the linker command
    - `process-log`: keeps your prompts, word for word, in `_documentation/prompts/`
    - `input-folder`: reads what you drop into `input/`
    - `inform-and-confirm-each-step`: real output after each step, no silent fallback
    - `explain-commands`: commands for you come explained and numbered
    - `verify-before-done`: "done" needs a check that really ran
    - `documentation-update`: docs follow the change
    - `commit-log-entry`: commit message and changelog entry
    - `code-file-header`: header and comments of code files

## Optional skills

- in `ai-workflows-shared/_optional/`; the linker skips every folder that starts with `_`

- **Modes**
    - `autopilot`: works alone while you are away, ends with a report (`/autopilot 2h <tasks>`)
    - `produce-mode`: fast and end to end
    - `study-mode`: teaches, you do the work
- **Principles**
    - `design-principles`: one source of truth, one job per module
    - `input-format-versioning`: stored data carries a version
    - `fit-instead-of-scroll`, `themed-ui-consistency`, `keybinding-by-position`: user interfaces
- **Procedure, code**
    - `clean-main-entrypoint`, `no-args-usage-guide`, `tool-settings`: scripts and tools
    - `separate-data-from-logic`, `legacy-code`, `optimize`, `version-bump`
    - `cpp-project`, `database-schema-as-code`
- **Procedure, working together**
    - `agent-squad`: eight agents in a cycle, costly; needs the files in `_optional/agents/`
    - `cp`: takes the next prompt from your progress log
    - `study-docs`: learning notes as docs
    - `task-report`: report for a task tracker
    - `terminal-output-log`: the agent reads your terminal output from a file
    - `visual`: fetches your newest screenshots; set the folder in its script first

## Turn an optional skill on

1. **For all projects:** move it out of `_optional/`, in the folder of the source of truth
    ```bash
    mkdir -p ai-workflows-shared/modes
    git mv ai-workflows-shared/_optional/modes/autopilot ai-workflows-shared/modes/autopilot
    ```
    - PowerShell: `New-Item -ItemType Directory -Force ai-workflows-shared/modes` instead of the first line
    - `agent-squad` also needs its agents: `git mv ai-workflows-shared/_optional/agents ai-workflows-shared/agents`
2. **For one project only:** copy it to `_documentation/ai-workflows-private/<skill>/`
3. Run the linker in the project, then start a new session.

- why not all at once: every description is loaded in every session; few and fitting skills are found more reliably
- a skill may name one that isn't linked; the agent then works without it

## Turn a skill off

- for all projects: move it back to `_optional/` and run the linker in each project
- for one project: a private skill with the same name replaces it; write in it what applies here instead

## Changes

- 2027-01-01 — first version
