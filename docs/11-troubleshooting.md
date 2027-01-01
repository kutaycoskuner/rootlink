# 11 Troubleshooting

## `cannot create symlink` on Windows

- cause: no right to create symlinks
- fix: turn on Developer Mode in the Windows settings, open a new terminal, run it again; or use an admin terminal

## The agent doesn't see a skill

1. start a new session: skills are read at the start
2. run the linker with `--dry-run`: the skill must be listed, as `OK`
    - not listed: its file isn't named exactly `SKILL.md`, or a folder above it starts with `_`
    - `SKIP`: a real folder with that name is in the way
3. check the frontmatter: a `: ` or ` #` in the description breaks it

## The skill is there but doesn't start

- call it by name; if it then works, its description lacks the words you used

## `python` is called `python3`

- commands: type `python3` instead
- the hook: change `python` to `python3` in `ai-workflows-shared/_settings/settings.json`, otherwise **the guard is off**
- test it: `/hooks` in Claude Code, then ask for a file outside the project; `fs_guard` must refuse

## `fs_guard` blocks something harmless

- the message names the path it saw; text in a command that looks like a path counts too, e.g. a search pattern that starts with `/`
- say it differently, or use the agent's search tool instead of the shell
- really needed outside: link the folder into `.linked_projects/` yourself

## A skill is `BLOCKED`

- it came from someone else and isn't approved, or a file changed since
- a `__pycache__/` folder made by running its script counts as a change: delete that folder

## Links are broken after moving the source of truth

- delete the two links from [Connect a project](03-connect-a-project.md#the-two-links), run `bind_project.py` again, then the linker with `clean`

## Git shows `_documentation` or `.claude`

- the linker adds the ignore lines; run it once
- already committed: `git rm -r --cached <path>` takes it out of git and keeps the files
    - for the link `_documentation` leave out `-r`

## Changes

- 2027-01-01 — first version
