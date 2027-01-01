#!/usr/bin/env python3
# -----------------------------------------------------------------------------------------
#   author          : rootlink contributors
#   ai-contributors : Claude Opus 5.5 (claude-opus-5-5)
#   last update     : 2027-01-01
#   disclaimer      : Provided as is, without warranty of any kind; use at your own risk.
#                     Check outputs before relying on them.
#
#   registered in .claude/settings.json; Claude Code runs it, not the user
# -----------------------------------------------------------------------------------------
"""
fs_guard.py -- Claude Code PreToolUse hook that enforces fs-access-limit's write rules.

Skills are instructions the agent can miss; this hook is run by Claude Code before every
file or shell tool call, in every permission mode (auto included), and can block the call
(deny) or make Claude Code ask the user (ask).

Steps:
  1. read the tool call (JSON on stdin)
  2. file tools (Write, Edit, MultiEdit, NotebookEdit): check the resolved path
       - agent's scratchpad and memory folder         -> allowed
       - .claude/settings*.json, .claude/hooks/, .claude/write-exceptions.json -> ask
       - inside the project folder                     -> allowed
       - through a symlink into ai-workflows-shared/-private -> ask
       - through a symlink to _documentation/prompts/<YYYYMM>-prompts.md -> allowed
       - through a symlink listed in .claude/write-exceptions.json -> its mode (allow / ask),
         deny for file types not in its "types"
       - through a symlink named data or .data in the project root -> allowed (built in,
         fs-access-limit rule 11; only links that already exist)
       - anything else (outside, other symlinked places) -> deny
  3. shell tools (Bash, PowerShell): check the command text
       - creates a symlink, or runs link_skills.py or bind_project.py without --dry-run/--help -> deny
       - names a path outside the project folder (absolute, or with ..),
         other than the agent's scratchpad and memory folder and the
         write-exceptions targets (those: ask when their mode is ask)       -> deny
       - anything else                                                       -> allowed
         (a script that builds a path internally can't be seen from the command text)

Per-project exceptions (optional, a real file in the project, not shared):
  <project>/.claude/write-exceptions.json
  {"writable_links": [{"path": ".linked_projects/<repo>", "mode": "ask"},
                      {"path": "<course>/linked_notes", "mode": "allow", "types": [".md", ".mdx"]}]}
  path: a symlinked folder, relative to the project; mode: allow (no question) or ask.

Requires: Python 3.9+. Input: Claude Code's hook JSON on stdin; CLAUDE_PROJECT_DIR set by
Claude Code. Output: a permission decision as JSON on stdout, nothing when the call is fine.
Gotcha: if this script itself fails, it denies (fail closed); if python is missing, Claude
Code treats the hook error as non-blocking, so check /hooks after setting it up.
"""

import json
import os
import re
import sys
import tempfile
from pathlib import Path

FILE_TOOLS = {"Write": "file_path", "Edit": "file_path", "MultiEdit": "file_path",
              "NotebookEdit": "notebook_path"}
SHELL_TOOLS = {"Bash", "PowerShell"}
SKILL_TREES = ("ai-workflows-shared", "ai-workflows-private")
EXCEPTIONS_FILE = "write-exceptions.json"   # in <project>/.claude/
DATA_LINKS = ("data", ".data")              # root-level symlinks the user made for personal data (rule 11)
MODES = ("allow", "ask")
PROMPT_LOG = re.compile(r"^\d{6}-prompts\.md$")

SYMLINK_PATTERNS = [
    r"-ItemType\s+['\"]?(?:SymbolicLink|Junction|HardLink)",
    r"\bln\s+(?:-\w*\s+)*-\w*s",
    r"\bmklink\b",
    r"\bos\.(?:symlink|link)\(",
    r"\.(?:symlink_to|hardlink_to)\(",
]
LINKER = re.compile(r"link_skills\.py|bind_project\.py")
LINKER_READ_ONLY = re.compile(r"--dry-run|--help|\s-h\b")

END = r"[^\s\"'|;&<>()`,]*"                    # rest of a path token
WIN_PATH = re.compile(r"(?<![\w/])[A-Za-z]:[\\/]" + END)                  # C:\... or C:/...
POSIX_PATH = re.compile(r"(?:^|(?<=[\s\"'=(]))(?:/|~/|\$HOME/|\$env:\w+\\)" + END)  # /c/..., ~/...
PARENT_PATH = re.compile(r"(?:^|(?<=[\s\"'=(]))(?:" + END + r"[\\/])?\.\.(?:[\\/]" + END + r")?(?=$|[\s\"'|;&<>)`,])")
HARMLESS = {"/dev/null", "/dev/stdin", "/dev/stdout", "/dev/stderr", "/"}


def decide(decision: str, reason: str) -> None:
    """Prints a permission decision for Claude Code and stops."""
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": f"fs_guard: {reason}",
    }}))
    sys.exit(0)


def is_inside(path: Path, root: Path) -> bool:
    path_s = os.path.normcase(os.path.abspath(path))
    root_s = os.path.normcase(os.path.abspath(root))
    return path_s == root_s or path_s.startswith(root_s.rstrip(os.sep) + os.sep)


def is_own_space(real: Path) -> bool:
    """The agent's session scratchpad and its memory folders (fs-access-limit rule 4)."""
    if is_inside(real, Path(tempfile.gettempdir()) / "claude"):
        return True
    projects = Path.home() / ".claude" / "projects"
    if is_inside(real, projects):
        rel = Path(os.path.abspath(real)).relative_to(Path(os.path.abspath(projects))).parts
        return len(rel) >= 2 and rel[1] == "memory"
    return False


def load_exceptions(project: Path) -> list[dict]:
    """
    Reads <project>/.claude/write-exceptions.json, plus a built-in allow entry for each
    root-level `data` / `.data` symlink; each entry gets its folder as written (`link`) and
    resolved (`real`). No file means only the built-in entries; a broken one raises, so the
    call is denied.
    """
    file = project / ".claude" / EXCEPTIONS_FILE
    entries = json.loads(file.read_text(encoding="utf-8")).get("writable_links", []) if file.is_file() else []
    # rule 11: a user-made data link in the project root is writable like the project itself
    entries = [{"path": name, "mode": "allow"} for name in DATA_LINKS if (project / name).is_symlink()] + entries
    result = []
    for entry in entries:
        if entry.get("mode") not in MODES:
            raise ValueError(f"{file}: mode must be one of {MODES}, got {entry.get('mode')!r}")
        link = Path(os.path.abspath(project / entry["path"]))
        types = [t.lower() for t in entry.get("types", [])]
        result.append({"path": entry["path"], "link": link, "real": link.resolve(),
                       "mode": entry["mode"], "types": types})
    return result


def check_exception(lexical: Path, real: Path, exceptions: list[dict]) -> None:
    """Applies a write exception, if one covers the path; returns when none does."""
    for exc in exceptions:
        if is_inside(lexical, exc["link"]) or is_inside(real, exc["real"]):
            if exc["types"] and real.suffix.lower() not in exc["types"]:
                decide("deny", f"{lexical}: only {', '.join(exc['types'])} files may be written in "
                               f"{exc['path']} (.claude/{EXCEPTIONS_FILE})")
            if exc["mode"] == "ask":
                decide("ask", f"{lexical} is in {exc['path']}, writable after asking "
                              f"(.claude/{EXCEPTIONS_FILE})")
            sys.exit(0)  # allow: let the call through without a decision


def check_file(path_str: str, project: Path) -> None:
    """Step 2: decides on a file write by its resolved path."""
    path = Path(path_str)
    lexical = Path(os.path.abspath(path if path.is_absolute() else project / path))
    real = lexical.resolve()

    if is_own_space(real):
        return
    claude_dir = project / ".claude"
    if is_inside(lexical, claude_dir / "hooks") or (
            is_inside(lexical.parent, claude_dir) and lexical.parent.name == ".claude"
            and (lexical.name.startswith("settings") or lexical.name == EXCEPTIONS_FILE)):
        decide("ask", f"{lexical} changes the agent's own guard rules")
    if is_inside(real, project.resolve()):
        return
    if not is_inside(lexical, project):
        decide("deny", f"{lexical} is outside the project folder {project} (fs-access-limit rule 4)")

    docs = project / "_documentation"
    for name in SKILL_TREES:
        tree = docs / name
        if tree.exists() and is_inside(real, tree.resolve()):
            decide("ask", f"{lexical} is in {name}, reached through a symlink (fs-access-limit rule 8)")
    if docs.exists():
        prompts = docs.resolve() / "prompts"
        if is_inside(real.parent, prompts) and real.parent == prompts and PROMPT_LOG.match(real.name):
            return
    check_exception(lexical, real, load_exceptions(project))
    decide("deny", f"{lexical} resolves through a symlink to {real}; writing there is forbidden "
                   f"(fs-access-limit rules 7-8)")


def to_local_path(token: str, cwd: Path) -> Path:
    """Turns a path as written in a shell command into an absolute local path."""
    token = token.strip("\"'")
    drive = re.match(r"^/([A-Za-z])(/|$)", token)  # Git Bash style /c/Users/...
    if drive and os.name == "nt":
        token = f"{drive.group(1)}:\\" + token[3:]
    token = re.sub(r"^\$env:(\w+)", lambda m: os.environ.get(m.group(1), m.group(0)), token)
    token = os.path.expanduser(token.replace("$HOME", "~", 1))
    path = Path(token)
    return Path(os.path.abspath(path if path.is_absolute() else cwd / path))


def check_shell(command: str, project: Path, cwd: Path) -> None:
    """Step 3: decides on a shell command by its text."""
    for pattern in SYMLINK_PATTERNS:
        if re.search(pattern, command, re.IGNORECASE):
            decide("deny", "creating symlinks is forbidden for the agent; give the user the "
                           "command (fs-access-limit rule 7)")
    if LINKER.search(command) and not LINKER_READ_ONLY.search(command):
        decide("deny", "this script creates symlinks; the user runs it (fs-access-limit rule 7)")
    tokens = [m.group(0) for p in (WIN_PATH, POSIX_PATH, PARENT_PATH) for m in p.finditer(command)]
    exceptions = None
    asks = []
    for token in tokens:
        if token.strip("\"'") in HARMLESS:
            continue
        path = to_local_path(token, cwd)
        if is_inside(path, project) or is_own_space(path.resolve()):
            continue
        exceptions = load_exceptions(project) if exceptions is None else exceptions
        covering = [e for e in exceptions if is_inside(path.resolve(), e["real"])]
        if not covering:
            decide("deny", f"the command names {token}, outside the project folder {project} "
                           f"(fs-access-limit rule 4)")
        if covering[0]["mode"] == "ask":
            asks.append(token)
    if asks:
        decide("ask", f"the command names {', '.join(asks)}, writable after asking "
                      f"(.claude/{EXCEPTIONS_FILE})")


def main() -> int:
    # 1. read the tool call
    data = json.load(sys.stdin)
    tool = data.get("tool_name", "")
    tool_input = data.get("tool_input") or {}
    project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd())
    cwd = Path(data.get("cwd") or project)

    # 2. file tools, 3. shell tools
    if tool in FILE_TOOLS and tool_input.get(FILE_TOOLS[tool]):
        check_file(tool_input[FILE_TOOLS[tool]], project)
    elif tool in SHELL_TOOLS and tool_input.get("command"):
        check_shell(tool_input["command"], project, cwd)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as exc:  # fail closed: an unreadable call is not let through
        decide("deny", f"guard error ({type(exc).__name__}: {exc})")
