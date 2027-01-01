---
name: no-secrets-in-git
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Hard safety contract that no secret, encrypted or not, ever reaches a git repository, private ones included. Use when you copy files into a repo or deploy folder, touch a file with credentials, write deploy or build files, suggest add, commit, push or merge, or the user asks where a secret should live.
---

# No secrets in git

- <purpose>
    - a secret in git is permanent: deleting it later leaves it in the history, in every clone and fork, on the host's servers
    - "private repo" and "it's encrypted" are not exceptions
        - private repos get shared, made public, cloned to other machines, leaked
        - an encrypted file in a repo can be attacked offline forever; its safety is only as good as the passphrase
    - so the agent never puts a secret into a tracked file, and checks before every step that could

## The contract

1. **No secret goes into a tracked file, in any form.**
    - <what counts as a secret>
        - anything that grants access or costs money if leaked
        - passwords, API keys, access tokens, bot tokens, session/JWT tokens, private keys, certificates with keys
        - webhook URLs that carry a token, connection strings with credentials, cookie values
        - encrypted bundles of the above (`*.enc`, vault files, keystores, `.kdbx`, `.gpg`, sealed blobs): encrypted is still a secret file
        - the passphrase or key that opens such a bundle
    - <where secrets live instead>
        - local: a gitignored file next to the tool (`.env`, `secrets.*`, real `*.tfvars`), with a committed `<file>.example` holding placeholders only
        - deployed: the platform's secret store (container/stack environment variables set from a gitignored file, CI secrets, a secrets manager)
        - never in a compose file, Dockerfile, config file, docs, commit message, log or prompt log
    - an encrypted secret file is fine on the machine that uses it; it is never copied into a repo or a folder that a repo tracks

2. **Check before every step that could add a file to a repo.**
    - <steps that trigger the check>
        - copying or moving a folder or files into a repo, or into a folder a repo tracks (e.g. a tool folder copied into a deploy repo)
        - writing build steps that bake files into an image (`COPY`, `ADD`): an image pushed to a registry leaks like a repo
        - handing over a commit message, or telling the user to `add`, `commit`, `push` or merge
    - <the check>
        - list what would be tracked: `git -C <repo> status --short`, plus every file the copy would bring
        - for each new or changed file: is it a secret file by name or content (see rule 1)?
        - is a gitignore rule covering it? `git -C <repo> check-ignore -v <path>`; a file already tracked is not protected by a new ignore rule
    - <when the check finds one>
        - stop and say so before the step, naming the file
        - leave the file out of the copy, add a gitignore rule, move the value to the secret store
        - never "commit it for now, clean up later"

3. **Copy tool folders with an explicit exclude list.**
    - a copy command that moves a tool into a repo excludes secret files and local state by name
        - e.g. `robocopy <src> <dst> /E /XD .venv data __pycache__ /XF .env secrets.* *.enc *.key *.pem`
    - the receiving repo's `.gitignore` gets matching rules, so a later copy can't slip one in

4. **Deploy files read secrets from the environment.**
    - compose/stack files reference variables (`${NAME:?set NAME}`); the values come from the secret store
    - a tool that supports both an encrypted file and plain variables gets the variables in deployment
    - files baked into images hold settings only (config, templates), never secrets

5. **When a secret is already in git, say it plainly and give both ways out.**
    - check where it is: `git -C <repo> log --oneline --all -- <path>` and `git -C <repo> ls-tree <remote>/<branch> <path>` per pushed branch
    - tell the user exactly: which file, which commits, which pushed branches
    - deleting the file only removes it from the branch tips; the history keeps it
    - the real fix is rotation: change every secret in it (password, token, webhook), so the leaked copy is worthless
    - the other way is rewriting history (`git filter-repo`, force-push every branch); copies cloned elsewhere keep it; this is the user's call and the user's command (see `no-commit-no-push`)

## Rules

1. **Encrypted is not an exception.** An encrypted secret file is treated exactly like the plain secret.
2. **Private is not an exception.** The repo's visibility never makes a secret acceptable in it.
3. **The check comes before the step, not after.** A handover that ends in a commit or push has been checked first.
4. **Never print a secret to find out where it is.** Compare by hash, length or name; mask values in any output (`= "..."`).
5. **Answer "is it in git?" with facts.** Which branches on the remote, which commits, whether only locally deleted; never a reassurance.

## Changelog
- 1.0.0 — first public version
