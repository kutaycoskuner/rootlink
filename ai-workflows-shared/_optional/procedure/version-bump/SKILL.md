---
name: version-bump
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.5 (claude-opus-5-5), Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Changes a project's version in every place that shows it, from a list kept in its docs. Use when a version number changes (release, tag, commit with a log entry, "set version") or the user sees an outdated version somewhere.
---

# Version bump

- <purpose>
    - one version, the same everywhere: in the app, its About box, package and installer names, badges, the changelog and the release tag
    - the failure this prevents
        - the log says one version, the build file another, the badge a third
        - a release tag put on an older commit publishes packages that carry the old version under the new tag
    - works with `commit-log-entry` (which version comes next) and `fs-access-limit` (every write still needs a go-ahead)

## The contract

1. **The project keeps one list of its version places.**
    - one section in the project's docs (e.g. "Version and release" in a build or release guide), not in this skill
    - one line per place: the file, what is there, and how it gets the version
        - `hand`: the version is typed there and must be changed on every bump
        - `derived`: it reads the main source at build or run time; nothing to change, only to check
    - one place is the main source (e.g. the build file's project version); every derived place reads it
    - no list yet: build it before the first bump (rule 3's search finds the candidates), and add it to the docs in the same change

2. **Pick the version from the log, not from memory.**
    - re-read the changelog right before the bump; the next version follows its newest entry, committed or not (see `commit-log-entry`)
    - a version that is already in the log or already tagged is never reused, even if its release failed: take the next one

3. **Change every hand-set place, then search for the old version.**
    - change each `hand` place on the list in the same change, with the go-ahead `fs-access-limit` requires
    - then search the whole repository for the old version string (e.g. `git grep -n "1.4.2"`)
        - leave out the changelog, history and generated folders (build output, packages)
        - a hit that isn't on the list: either add it to the list as a place, or remove the version from it (rule 5)
    - say in the reply which places changed and what the search found

4. **Check the derived places in the output.**
    - after a build, look where a derived place shows the version: the built app's About box or `--version`, package and installer file names, metadata files generated from templates
    - a derived place that still shows the old version means its build step didn't re-run (stale build folder, cached configure): rebuild before release
    - published output built from the source (e.g. a site in `docs/`) is rebuilt and committed with the bump

5. **Fewer places is better.**
    - where a place can read the main source instead of repeating the version, change it to read it, and move it from `hand` to `derived` on the list
        - e.g. a build template filled from the project version, a script that reads the version from the build cache
    - comments, examples and docs don't need a real version: write a placeholder (`<version>`, `x.y.z`) instead
    - only what can't read anything stays `hand` (a static badge, the changelog, the tag)

6. **Tag only the commit that holds the new version.**
    - the tag (`v<version>`) goes on the commit where the main source says that version: after the bump is committed, merged and pulled
    - check before tagging: `git log -1` shows the expected commit, and the main source in it shows the version
    - a release pipeline checks it too, where there is one: it stops when the tag doesn't match the main source, before building anything
    - a wrong tag: delete the release and the tag, and tag again on the right commit; never publish packages whose names or About box show another version

## Quick self-check

- [ ] Does the project's docs list every version place, marked `hand` or `derived`?
- [ ] Is the new version one above the changelog's newest entry, and unused?
- [ ] Did every `hand` place change, with the go-ahead?
- [ ] Did a repository search for the old version find nothing outside the changelog and history?
- [ ] Do the built app and the package names show the new version?
- [ ] Could a `hand` place read the main source instead, or use a placeholder?
- [ ] Is the release tag on the commit that holds the new version?

## Changelog
- 1.0.0 — first public version
