# 08 Skills from other people

A skill is text your agent obeys and scripts it runs, with your files and rights. Treat it like a program from a stranger.

## The way in

```text
incoming/<skill>/ --scan--> --read as data--> --you approve--> approved/<skill>/ --linker--> .claude/skills/
```

1. **Put it in** `_documentation/ai-workflows-outer/incoming/<skill>/`.
    - never straight into `.claude/skills/`: from there it is active
2. **Have it checked:** `/skill-scanner <skill>`
    - a script searches for known tricks: hidden text, orders to ignore rules, data sent out, downloads that are run
    - the agent then reads every file as data and judges whether it does only what it claims
    - verdict: `reject`, `change first` or `nothing found`, with files, lines and a checksum
3. **Approve it yourself,** with the command from the verdict, in your own terminal, in the project's folder
    ```bash
    python .claude/skills/skill-scanner/scripts/approve_skill.py --approve <skill> --sha256 <checksum>
    ```
    - it scans again and asks you to type `yes`; it refuses to run without a real terminal
4. **Link it:** run the linker, start a new session.

## After that

- the linker compares every file with the approved checksums at each run; a changed, added or missing file means the link is removed
- a new version goes through `incoming/` again
- a foreign skill can't replace one of yours with the same name

## Limits

- the scan finds known patterns, mostly in English; "nothing found" is not "safe"
- checksums are compared when the linker runs, not each time the skill is used
- what an approved skill's script does on your machine is limited only by your agent's permissions

## Changes

- 2027-01-01 — first version
