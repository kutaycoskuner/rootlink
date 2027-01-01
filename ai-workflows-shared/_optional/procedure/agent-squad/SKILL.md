---
name: agent-squad
version: 1.0.0
author: rootlink contributors
ai-contributors: Claude Opus 5.6 (claude-opus-5-6)
last-update: 2027-01-01
description: Runs a complex task through a cycle of eight agents (research, analyze, plan, build, test, inner and outer critic, review). Costs many credits, so start it only when the user asks for the squad or types /agent-squad; when a task is still unsolved after two real attempts, suggest it in one line and wait.
---

# Agent squad

- <purpose>
    - solve complex tasks that one agent working alone doesn't get right, by splitting the work into roles that check each other
    - it is the expensive path, so it runs only when needed, with only the roles needed
    - the main session runs the cycle: it starts the agents, passes the reports on, keeps the handout and talks to the user

## When to use it

- the user asks for it: start with step 1
- the agent may suggest it, in one line, and waits for the answer
    - the task failed after two real attempts, or
    - it is large, uncertain and costly to get wrong
- never for small edits, questions, or a task one agent can do

## The roles

| Agent | Job | Gets |
|---|---|---|
| `squad-researcher` | sourced facts from the web | goal, open questions |
| `squad-analyzer` | mechanism, principles, what fits this case | goal, research, project files |
| `squad-planner` | steps, file list, "done when" checks | goal, analysis, project files |
| `squad-builder` | builds the approved plan | plan, skills to follow |
| `squad-tester` | tests, reports problems | goal, "done when" checks, touched files |
| `squad-critic-inner` | judges by the user's words and rules | request word for word, result, where the logs and skills are |
| `squad-critic-outer` | judges as an outsider | goal and result only |
| `squad-reviewer` | verdict; handout, or on `pass` the report for the user | all reports |

- the agents are in `ai-workflows-shared/agents/`, linked into `.claude/agents/`; each file sets its own model
- an agent is missing in this session: say so, ask the user to run the linker and start a new session; don't replace it silently

## Procedure

1. **Propose the run and wait.**
    - the goal in one or two lines, and what "solved" means
    - the roles to use and the number of agent runs in the first cycle
        - full cycle: 8; each `fix` cycle: 5 (builder, tester, both critics, reviewer)
        - facts are known: skip the researcher; the approach is clear: skip the analyzer too
        - a question without a build: researcher, analyzer, outer critic
        - always keep the tester and the reviewer when something is built
    - the handout file that will be written: `.temp/squad/<YYYYMMDD>-<topic>/handout.md`
        - `.temp/` isn't ignored by git in this project: say so
    - the user's yes covers these roles, one cycle and the handout file
2. **Start the handout.**
    - sections: goal, the user's request word for word, decisions, facts, plan, tried and failed, open points
    - only the main session writes it; add the short version of each report as it comes in
3. **Research, analyze, plan: one after the other.**
    - give each agent everything it needs in its prompt; it doesn't see this conversation
    - pass on the report it needs, not the whole history
4. **Stop for the user's approval of the plan.**
    - show the approach, the steps, the numbered file list and the "done when" checks
    - build only what was approved; the filesystem rules of the project still apply to every file
        - files that need their own go-ahead (e.g. through a symlink): ask for them here
5. **Build.**
    - one builder at a time
    - it stopped because of a missing file or a failing approach: ask the user, or go back to the planner
6. **Test and criticize, in parallel.**
    - start the tester and both critics in one message
    - the outer critic gets no plan, reasons or history
    - the critics judge the same finished state; nothing is edited while they run
7. **Review.**
    - give the reviewer all reports unshortened
    - write its handout part, or on `pass` its user report, into the handout file
8. **Act on the verdict.**
    - `pass`: step 9
    - `fix`, `replan` or `research`: tell the user the verdict, the main problems and what the next cycle costs, and ask before starting it
        - `fix` → step 5; `replan` → the planner in step 3; `research` → the researcher in step 3
        - a changed file list needs step 4 again
    - at most two cycles; then stop and show what is solved, what is open and what you would do next
        - more only when the user asks for it
9. **Report the result.**
    - on `pass`, show the reviewer's user report: result, what changed, proof, how to inspect it, what is not tested
        - the user doesn't see the agents' reports, so it must be in your message, not only in the handout file
        - first compare its file list with what really changed (e.g. `git status`, `git diff --stat`) and correct it if needed
        - keep it brief; add only the minor points left and the number of agent runs used
    - stopped without a `pass`: same parts, but lead with what doesn't work yet
    - never commit; suggest it as usual

## Saving credits

- pass file paths instead of file contents
- continue an agent that already knows the task (e.g. the builder in a `fix` cycle) when the tool allows it, instead of starting a new one
    - not the critics: they judge with fresh eyes
- keep the models set in the agent files; use a stronger one only when the user agrees

## Changelog
- 1.0.0 — first public version
