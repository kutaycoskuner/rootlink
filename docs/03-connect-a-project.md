# 03 Connect a project

## The two links

| Link | Points to | Made by |
|---|---|---|
| `<project>/_documentation` | `<source-of-truth>/projects/<name>/` | `bind_project.py` |
| `<source-of-truth>/projects/<name>/ai-workflows-shared` | `<source-of-truth>/ai-workflows-shared/` | `bind_project.py` |

- everything else builds on these two; the linker finds the skills through them

## With the tool

```bash
python tools/bind_project.py --run --project <path-to-project>
python tools/bind_project.py --run --project <path-to-project> --name <other-name>
```

- run it in the folder of the source of truth; add `--dry-run` to only look
- it checks everything first and changes nothing when something is in the way
- running it again is safe; an existing `projects/<name>/` is kept as it is
- then run the linker in the project, see [Skill symlinks](05-symlinks.md)

## By hand

- what the tool does, as single commands, with full paths

- **Windows, PowerShell**
    ```powershell
    Copy-Item -Recurse "<source-of-truth>\projects\_blank" "<source-of-truth>\projects\<name>"
    New-Item -ItemType SymbolicLink -Path "<source-of-truth>\projects\<name>\ai-workflows-shared" -Target "<source-of-truth>\ai-workflows-shared"
    New-Item -ItemType SymbolicLink -Path "<project>\_documentation" -Target "<source-of-truth>\projects\<name>"
    ```
- **macOS, Linux**
    ```bash
    cp -R "<source-of-truth>/projects/_blank" "<source-of-truth>/projects/<name>"
    ln -s "<source-of-truth>/ai-workflows-shared" "<source-of-truth>/projects/<name>/ai-workflows-shared"
    ln -s "<source-of-truth>/projects/<name>" "<project>/_documentation"
    ```

## Special cases

1. **The project already has a `_documentation/` folder.**
    - the tool stops; move the content to `<source-of-truth>/projects/<name>/`, remove the empty folder, run the tool again
2. **The project already has its own `AGENTS.md`.**
    - it stays, and the linker makes no entry file; the skills are linked as usual
3. **The project already has a `CLAUDE.md` with content.**
    - it stays and isn't ignored by git
    - to use the shared entry file, move its content to `_documentation/AGENTS.md` and leave the one line `@AGENTS.md`
4. **The project already has `.claude/settings.json`.**
    - it stays, so the guard hook is not active; add the `hooks` part of `ai-workflows-shared/_settings/settings.json` to it by hand
5. **Skills already lie in `.claude/skills/`.**
    - real folders are never touched (`SKIP`); move them to the shared or private folder and run the linker again

## A second machine

- clone the source of truth and the project, run `bind_project.py`, then the linker
- links are not in git, because they hold paths of one machine

## In a team

- the code repository holds nothing of rootlink, so teammates notice nothing
- skills the team should have too: commit them as real folders in the project's `.claude/skills/`, and add an exception to the ignore line `.claude/`
- a common source of truth: one private team repository; personal notes then belong in a folder its `.gitignore` covers

## Let the agent work in a second project

- an agent may only touch its own project; to let it read another one, link that into `.linked_projects/` yourself
    ```powershell
    New-Item -ItemType SymbolicLink -Path "<project>\.linked_projects\<other>" -Target "<path-to-other>"
    ```
- to let it write there too: an entry in `.claude/write-exceptions.json`, see [Safety](09-safety.md#let-the-agent-write-through-a-link)

## Disconnect

1. delete the links in `.claude/` and `.agents/`, then the link `_documentation`
    - remove the **link**, not its content: `Remove-Item <link>` without `-Recurse` in PowerShell, `rm <link>` without a slash at the end elsewhere
2. the notes stay in `<source-of-truth>/projects/<name>/`

## Changes

- 2027-01-01 — first version
