# 07 Write a skill

The full rules are in `ai-workflows-shared/procedure/add-new-skill/SKILL.md`; ask the agent for a skill and it follows them.

## When it is worth one

- you explained the same thing to the agent twice, or corrected the same mistake twice
- not for a fact about one project: that belongs in its docs or entry file

## Steps

1. **Choose the place.**
    - useful in any project: `ai-workflows-shared/<category>/<skill-name>/SKILL.md`
    - only here: `_documentation/ai-workflows-private/<skill-name>/SKILL.md`
2. **Copy the blank** `ai-workflows-shared/_templates/SKILL.md` and fill it in.
3. **Link it:** run the linker in the project, start a new session.
4. **Try it** with a request that should start it, and one that shouldn't.

## The description

- the only part an agent sees before it decides, so it does all the finding
- first sentence: what it is for; then `Use when ...` with situations and the words you would say
- at most about 350 characters, no rules or steps in it
- no `: ` and no ` #` inside: YAML reads them as a new field or a comment

## The text

- rules as numbered items with a bold lead, details as bullets, one fact each
- say why, where it isn't obvious: an agent applies a reason to cases the rule doesn't name
- general words and placeholders instead of the project you wrote it in
- long tables or examples: a second file in the skill's folder, named in `SKILL.md`
- scripts go in `scripts/` in the skill's folder

## Changing one

- edit the real file; it counts in all projects from the next session on
- raise `version`, update `last-update`, add a line to the changelog with the reason

## Changes

- 2027-01-01 — first version
