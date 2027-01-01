#!/usr/bin/env python3
# -----------------------------------------------------------------------------------------
#   author          : rootlink contributors
#   ai-contributors : unknown (before 2026-10-05), Claude Opus 5.5 (claude-opus-5-5),
#                     Claude Opus 5.6 (claude-opus-5-6)
#   last update     : 2027-01-01
#   disclaimer      : Provided as is, without warranty of any kind; use at your own risk.
#                     Check outputs before relying on them.
#
#   python _documentation/ai-workflows-shared/_scripts/link_skills.py update
# -----------------------------------------------------------------------------------------
"""
link_skills.py -- links a project's shared and private AI skills into .claude/ and .agents/.

Steps:
  1. clear old links in the target folders (`clean`: every symlink; `update`: only stale ones)
  2. link every shared skill        (ai-workflows-shared/<category>/<skill>/SKILL.md)
  3. link every private skill       (ai-workflows-private/<skill>/SKILL.md), then every skill
     from other people that the user approved (ai-workflows-outer/approved/<skill>/SKILL.md): only
     when its files are exactly those approved with skill-scanner/scripts/approve_skill.py, and
     never in place of an own skill. Others are reported, and lose their link
  4. link every agent               (agents/<agent>.md in ai-workflows-shared/ and -private/
                                     -> <project>/.claude/agents/), if it isn't there yet
  5. link the Claude Code settings  (ai-workflows-shared/_settings/settings.json and hooks/
                                     -> <project>/.claude/), which enforce the safeguard
                                     skills with a hook; a real file already there is left alone
  6. create the project's standard folders at its root (reports/, docs/, input/,
     .linked_projects/) and _documentation/progress/, _documentation/prompts/,
     _documentation/ai-reports/, _documentation/ai-workflows-outer/ (with incoming/ and
     approved/) if missing; without a _documentation/ those in it are skipped
  7. add the agent and local folders (.agents/, .claude/, _documentation, _documentation/,
     reports/, input/, .linked_projects/) to <project>/.gitignore if missing, under its `self` comment block;
     docs/ is not one of them: a project's docs are committed
  8. add the standard write exceptions (_documentation/ai-reports/ and _documentation/AGENTS.md, only
     .md, the user is asked each time) to <project>/.claude/write-exceptions.json if missing: the one
     list of where the agent may write through a link, read by hooks/fs_guard.py. An entry already
     there stays as it is
  9. the entry file, which tells an agent where things are in the project: create
     _documentation/AGENTS.md from _templates/AGENTS.md if missing, and link AGENTS.md at the
     project root to it. AGENTS.md is the only source; agents that look for another file name get a
     small text file holding just its path (CLAUDE.md, GEMINI.md). All three are added to
     .gitignore in step 7. A project with a real AGENTS.md at its root keeps it and gets none of
     this; a CLAUDE.md or GEMINI.md with other content stays, and isn't ignored

Each skill gets one symlink at the top level of every target, because agents only scan
the top level of their skills folder. Folders starting with `_` (_scripts, _templates)
are never searched. A private skill with the same name as a shared one replaces it in
this project (reported as OVERRIDE).

Requires: Python 3.9+; symlink rights (Windows: Developer Mode or an admin terminal).

Inputs -> outputs: the two skill folders -> symlinks in <project>/.claude/skills,
<project>/.agents/skills and <project>/.claude/agents, and the entry files at its root. Only
symlinks are ever created or removed there, never real files, except the pointer files of step 9.
Steps 6 to 8 only add: missing folders, missing .gitignore lines, missing exceptions; nothing
existing is changed or removed. Step 9 never changes an existing _documentation/AGENTS.md. The .gitignore block looks like this (created at the top if missing):
  # ---------------------------------------------------------------------------------------
  #               self
  # ---------------------------------------------------------------------------------------

Run (from the project root, where _documentation/ is):
  python _documentation/ai-workflows-shared/_scripts/link_skills.py update --dry-run   preview
  python _documentation/ai-workflows-shared/_scripts/link_skills.py update             add new, fix moved, remove stale
  python _documentation/ai-workflows-shared/_scripts/link_skills.py clean              remove all links, link fresh
  python _documentation/ai-workflows-shared/_scripts/link_skills.py --help             all options

Defaults: --project = current folder; --shared / --private = <project>/_documentation/
ai-workflows-shared / -private; --targets = <project>/.claude/skills <project>/.agents/skills.
A missing private folder is reported and skipped; a missing shared folder is an error.
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

SKILL_FILENAME = "SKILL.md"
AGENTS_DIRNAME = "agents"                      # <agent>.md files, in the shared and private folder
SETTINGS_DIRNAME = "_settings"
SETTINGS_ENTRIES = ("settings.json", "hooks")  # linked from _settings/ into <project>/.claude/
MODES = ("update", "clean")

# created when missing, relative to the project root; one whose parent is missing is skipped, so a
# real _documentation/ never takes the place of the symlink the user makes
ROOT_FOLDERS = ("reports", "docs", "input", ".linked_projects",
                "_documentation/progress", "_documentation/prompts", "_documentation/ai-reports",
                "_documentation/ai-workflows-outer", "_documentation/ai-workflows-outer/incoming",
                "_documentation/ai-workflows-outer/approved")
OUTER_DIRNAME = "ai-workflows-outer"           # skills from other people, in _documentation/
SCANNER_SCRIPTS = Path(__file__).resolve().parent.parent / "safeguards" / "skill-scanner" / "scripts"
EXCEPTIONS_FILE = "write-exceptions.json"      # in <project>/.claude/, read by hooks/fs_guard.py
ENTRY_FILE = "AGENTS.md"                       # the real one in _documentation/, its blank in _templates/
# file name -> its whole content: the path of AGENTS.md in the import syntax of the agent that reads it
ENTRY_POINTERS = {"CLAUDE.md": f"@{ENTRY_FILE}\n", "GEMINI.md": f"@./{ENTRY_FILE}\n"}
WRITE_EXCEPTIONS = ({"path": "_documentation/ai-reports", "mode": "ask", "types": [".md"],
                     "note": "only when the user directly asks for a report"},
                    {"path": f"_documentation/{ENTRY_FILE}", "mode": "ask", "types": [".md"],
                     "note": "the project's entry file: only after the user agreed to the changed lines"})
GITIGNORE_BLOCK_TITLE = "self"                 # the .gitignore comment block the entries go under
# docs/ is created (ROOT_FOLDERS) but never ignored: a project's docs belong in git
# `_documentation` without the slash too: `name/` matches only real folders, and it is usually a symlink
GITIGNORE_ENTRIES = (".agents/", ".claude/", "_documentation", "_documentation/", "reports/", "input/",
                     ".linked_projects/")
GITIGNORE_SEPARATOR = "# " + "-" * 88          # the dashed line above and below a block title
SEPARATOR_RE = re.compile(r"^#\s*-{10,}\s*$")


def parse_args() -> argparse.Namespace:
    """Defines the CLI."""
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("mode", choices=MODES,
                        help="update: keep links in sync; clean: remove every symlink first.")
    parser.add_argument("--project", type=Path, default=Path.cwd(),
                        help="Project root (default: current folder).")
    parser.add_argument("--shared", type=Path,
                        help="Shared skills folder (default: <project>/_documentation/ai-workflows-shared).")
    parser.add_argument("--private", type=Path,
                        help="Private skills folder (default: <project>/_documentation/ai-workflows-private).")
    parser.add_argument("--targets", nargs="+", type=Path,
                        help="Folders to fill with links (default: <project>/.claude/skills <project>/.agents/skills).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show what would happen without changing anything.")
    return parser.parse_args()


def resolve_paths(args: argparse.Namespace) -> tuple[Path, Path, list[Path]]:
    """Fills in the defaults; returns (shared, private, targets) as absolute paths."""
    project = args.project.expanduser().resolve()
    docs = project / "_documentation"
    shared = (args.shared or docs / "ai-workflows-shared").expanduser().resolve()
    private = (args.private or docs / "ai-workflows-private").expanduser().resolve()
    targets = args.targets or [project / ".claude" / "skills", project / ".agents" / "skills"]
    return shared, private, [t.expanduser().absolute() for t in targets]


def find_skill_dirs(root: Path) -> list[Path]:
    """
    Returns every folder under `root` that directly contains SKILL.md.

    Folders whose name starts with `_` are skipped (scripts, templates), and paths are
    resolved so links point at the real folder, not through another symlink.
    """
    found = []
    for skill_file in root.rglob(SKILL_FILENAME):
        rel_parts = skill_file.relative_to(root).parts
        # exact, case-sensitive name: rglob matches skill.md too on Windows
        if skill_file.name != SKILL_FILENAME or any(p.startswith("_") for p in rel_parts):
            continue
        found.append(skill_file.parent.resolve())
    return sorted(set(found))


def collect_skills(shared: Path, private: Path) -> dict[str, Path]:
    """
    Maps skill name -> folder, shared first, then private on top of it.

    Two skills with the same name inside one folder are a conflict: the second is skipped.
    """
    skills: dict[str, Path] = {}
    for label, root in (("shared", shared), ("private", private)):
        if not root.is_dir():
            print(f"[{label}] no folder at {root} -- skipping {label} skills.")
            continue
        seen_here: dict[str, Path] = {}
        dirs = find_skill_dirs(root)
        print(f"[{label}] {len(dirs)} skill(s) in {root}")
        for skill_dir in dirs:
            name = skill_dir.name
            if name in seen_here:
                print(f"  [CONFLICT] '{name}' twice in {label}: {seen_here[name]} and {skill_dir}"
                      f" -- skipping the second, rename one of them.")
                continue
            seen_here[name] = skill_dir
            if name in skills:
                print(f"  [OVERRIDE] {name}: private replaces shared ({skills[name]})")
            skills[name] = skill_dir
    print()
    return skills


def add_outer_skills(skills: dict[str, Path], outer: Path) -> None:
    """
    Step 3, second part: adds the approved, unchanged skills from other people to `skills`.

    An own skill always wins, so an outside one can't replace e.g. a safeguard. Without the
    scanner's scripts nothing is added: unchecked means not linked.
    """
    if not outer.is_dir():
        return
    print(f"[outer] {outer}")
    sys.path.insert(0, str(SCANNER_SCRIPTS))
    sys.dont_write_bytecode = True  # no __pycache__ in the skill tree
    try:
        from approve_skill import approved_skills
    except ImportError as exc:
        print(f"  [BLOCKED]  all: the skill scanner is missing ({exc}) -- linking none of them.\n")
        return
    finally:
        sys.path.remove(str(SCANNER_SCRIPTS))
    approved, notes = approved_skills(outer)
    own = {name.lower() for name in skills}  # Windows folders ignore upper and lower case
    for name, folder in approved.items():
        if name.lower() in own:
            print(f"  [BLOCKED]  {name}: you have an own skill with this name")
        else:
            skills[name] = folder
            print(f"  [APPROVED] {name}")
    for note in notes:
        print(f"  {note}")
    if not approved and not notes:
        print("  no skills from other people")
    print()


def _link_destination(link_path: Path) -> Path:
    """Where a symlink points, without requiring that place to exist."""
    dest = Path(os.readlink(link_path).removeprefix("\\\\?\\"))  # Windows extended-length prefix
    return dest if dest.is_absolute() else link_path.parent / dest


def _is_inside(path: Path, root: Path) -> bool:
    path_s = os.path.normcase(os.path.abspath(path))
    root_s = os.path.normcase(os.path.abspath(root))
    return path_s == root_s or path_s.startswith(root_s + os.sep)


def _remove(link_path: Path, reason: str, dry_run: bool) -> None:
    if dry_run:
        print(f"  [WOULD REMOVE] {link_path.name} ({reason})")
        return
    link_path.unlink()
    print(f"  [REMOVED]  {link_path.name} ({reason})")


def clear_links(target: Path, skills: dict[str, Path], sources: list[Path],
                clean: bool, dry_run: bool) -> None:
    """
    Step 1: removes old symlinks from `target`; real files and folders are never touched.

    clean: every symlink goes. update: only broken links, and links into the skill folders
    whose skill no longer exists. Links to other places stay, they may be hand-made.
    """
    if not target.is_dir():
        return
    for link_path in sorted(target.iterdir()):
        if not link_path.is_symlink():
            continue
        dest = _link_destination(link_path)
        if clean:
            _remove(link_path, "clean setup", dry_run)
        elif not dest.exists() and link_path.name not in skills:
            _remove(link_path, f"broken, was {dest}", dry_run)
        elif link_path.name not in skills and any(_is_inside(dest, s) for s in sources):
            _remove(link_path, "source no longer exists or isn't approved", dry_run)


def link_skills(target: Path, skills: dict[str, Path], sources: list[Path],
                clean: bool, dry_run: bool) -> None:
    """
    Steps 2-4: creates or repoints one symlink per skill (folder) or agent (file) in `target`.

    An existing link is repointed when it is broken (skill moved), points into the skill
    folders (e.g. now overridden by private), or was just removed by `clean`. A link to
    somewhere else, or a real folder with the skill's name, is left alone and reported.
    """
    if not dry_run:
        target.mkdir(parents=True, exist_ok=True)
    for name, skill_dir in sorted(skills.items()):
        link_path = target / name
        action = "LINK"
        if link_path.is_symlink():
            dest = _link_destination(link_path)
            if os.path.normcase(str(link_path.resolve())) == os.path.normcase(str(skill_dir)):
                if not clean:
                    print(f"  [OK]       {name}")
                    continue
            elif not clean and dest.exists() and not any(_is_inside(dest, s) for s in sources):
                print(f"  [SKIP]     {name}: link points elsewhere ({dest}) -- run `clean` to replace it")
                continue
            action = "RELINK"
        elif link_path.exists():
            print(f"  [SKIP]     {name}: a real file/folder is there, not touching it")
            continue

        if dry_run:
            print(f"  [WOULD {action}] {name} -> {skill_dir}")
            continue
        if link_path.is_symlink():
            link_path.unlink()
        try:
            link_path.symlink_to(skill_dir, target_is_directory=skill_dir.is_dir())
        except OSError as exc:
            sys.exit(f"Error: cannot create symlink {link_path} ({exc}).\n"
                     f"On Windows, turn on Developer Mode or use an admin terminal.")
        print(f"  [{action}ED] {name} -> {skill_dir}")


def collect_agents(shared: Path, private: Path) -> dict[str, Path]:
    """Maps an agent's file name -> file, shared first, then private on top of it."""
    agents: dict[str, Path] = {}
    for label, root in (("shared", shared), ("private", private)):
        for file in sorted((root / AGENTS_DIRNAME).glob("*.md")):
            if file.name in agents:
                print(f"  [OVERRIDE] {file.name}: {label} replaces {agents[file.name]}")
            agents[file.name] = file.resolve()
    return agents


def link_agents(project: Path, shared: Path, private: Path, sources: list[Path],
                clean: bool, dry_run: bool) -> None:
    """
    Step 4: links every agent into <project>/.claude/agents/, by the same rules as skills.

    When .claude/agents is itself a link, its agents are already there; linking into it would
    write into the folder it points to, so it is left alone.
    """
    target = project / ".claude" / AGENTS_DIRNAME
    print(f"{'[DRY RUN] ' if dry_run else ''}agents {target}:")
    agents = collect_agents(shared, private)
    if target.is_symlink():
        state = "[OK]  " if target.exists() else "[SKIP]"
        print(f"  {state}     the whole folder is a link to {_link_destination(target)}\n")
        return
    clear_links(target, agents, sources, clean, dry_run)
    if agents:
        link_skills(target, agents, sources, clean, dry_run)
    else:
        print(f"  no {AGENTS_DIRNAME}/*.md in the shared or private folder.")
    print()


def link_settings(project: Path, shared: Path, clean: bool, dry_run: bool) -> None:
    """
    Step 5: links each entry of ai-workflows-shared/_settings/ into <project>/.claude/.

    Same rules as for skills: a correct link stays, a link elsewhere is replaced only by
    `clean`, and a real file or folder (a project's own settings) is never touched.
    """
    source_root = shared / SETTINGS_DIRNAME
    target = project / ".claude"
    print(f"{'[DRY RUN] ' if dry_run else ''}settings {target}:")
    if not source_root.is_dir():
        print(f"  no folder at {source_root} -- skipping settings.\n")
        return
    if not dry_run:
        target.mkdir(parents=True, exist_ok=True)
    for name in SETTINGS_ENTRIES:
        source = (source_root / name).resolve()
        link_path = target / name
        if not source.exists():
            print(f"  [MISSING]  {name}: not in {source_root}")
            continue
        action = "LINK"
        if link_path.is_symlink():
            if os.path.normcase(str(link_path.resolve())) == os.path.normcase(str(source)):
                print(f"  [OK]       {name}")
                continue
            if not clean:
                print(f"  [SKIP]     {name}: link points elsewhere ({_link_destination(link_path)})"
                      f" -- run `clean` to replace it")
                continue
            action = "RELINK"
        elif link_path.exists():
            print(f"  [SKIP]     {name}: a real file/folder is there (the project's own), not touching it")
            continue

        if dry_run:
            print(f"  [WOULD {action}] {name} -> {source}")
            continue
        if link_path.is_symlink():
            link_path.unlink()
        try:
            link_path.symlink_to(source, target_is_directory=source.is_dir())
        except OSError as exc:
            sys.exit(f"Error: cannot create symlink {link_path} ({exc}).\n"
                     f"On Windows, turn on Developer Mode or use an admin terminal.")
        print(f"  [{action}ED] {name} -> {source}")
    print()


def make_root_folders(project: Path, dry_run: bool) -> None:
    """
    Step 6: creates each of ROOT_FOLDERS (relative to the project root) when it is missing.

    An existing folder (or a link to one) is reported OK; a file or broken link with the
    same name is reported and left alone. A folder whose parent is missing is skipped.
    """
    print(f"{'[DRY RUN] ' if dry_run else ''}folders {project}:")
    planned = set()  # in a dry run: folders that would exist by now
    for name in ROOT_FOLDERS:
        path = project / name
        if path.is_dir():
            print(f"  [OK]       {name}/")
        elif path.exists() or path.is_symlink():
            print(f"  [SKIP]     {name}: something that is not a folder is there, not touching it")
        elif not path.parent.is_dir() and path.parent not in planned:
            print(f"  [SKIP]     {name}: no folder at {path.parent}")
        elif dry_run:
            planned.add(path)
            print(f"  [WOULD CREATE] {name}/")
        else:
            path.mkdir()
            print(f"  [CREATED]  {name}/")
    print()


def _is_old_entry_link(path: Path, project: Path) -> bool:
    """True for a pointer name that is still a link to the entry file, as this script first made them."""
    master = (project / "_documentation" / ENTRY_FILE).resolve()
    return path.is_symlink() and os.path.normcase(path.resolve()) == os.path.normcase(master)


def entry_names(project: Path) -> tuple[str, ...]:
    """
    The entry files at the root that this script manages: AGENTS.md, and each pointer file that
    is missing, already holds exactly its pointer, or is an old link to the entry file.

    None at all when AGENTS.md itself is a real file (the project has its own entry file), or
    when there is no _documentation/ to keep the real one in.
    """
    entry = project / ENTRY_FILE
    if (entry.exists() and not entry.is_symlink()) or not (project / "_documentation").is_dir():
        return ()
    names = [ENTRY_FILE]
    for name, content in ENTRY_POINTERS.items():
        path = project / name
        if path.is_symlink():
            managed = _is_old_entry_link(path, project)
        else:
            managed = not path.exists() or (path.is_file() and path.read_bytes().split() == content.encode().split())
        if managed:
            names.append(name)
    return tuple(names)


def write_pointers(project: Path, names: tuple[str, ...], dry_run: bool) -> None:
    """Writes the pointer files in `names`; an old link is removed first, so it isn't written through."""
    for name, content in ENTRY_POINTERS.items():
        path = project / name
        if name not in names:
            print(f"  [SKIP]     {name}: has other content or links elsewhere (the project's own), not touching it")
        elif path.exists() and not path.is_symlink():
            print(f"  [OK]       {name}")
        elif dry_run:
            print(f"  [WOULD {'REPLACE LINK' if path.is_symlink() else 'CREATE'}] {name} (text: {content.strip()})")
        else:
            if path.is_symlink():
                path.unlink()
            path.write_text(content, encoding="utf-8")
            print(f"  [CREATED]  {name} (text: {content.strip()})")


def make_entry_file(project: Path, shared: Path, clean: bool, dry_run: bool) -> None:
    """Step 9: creates _documentation/AGENTS.md when missing, the root link to it and the pointer files."""
    print(f"{'[DRY RUN] ' if dry_run else ''}entry file {project}:")
    names = entry_names(project)
    if not names:
        print(f"  [SKIP]     the project has its own {ENTRY_FILE}, or no _documentation/ folder\n")
        return

    master = project / "_documentation" / ENTRY_FILE
    template = shared / "_templates" / ENTRY_FILE
    if master.exists():
        print(f"  [OK]       _documentation/{ENTRY_FILE}")
    elif not template.is_file():
        print(f"  [MISSING]  no template at {template} -- skipping the entry file.\n")
        return
    elif dry_run:
        print(f"  [WOULD CREATE] _documentation/{ENTRY_FILE} (from the template, to be filled in)")
    else:
        master.write_bytes(template.read_bytes())
        print(f"  [CREATED]  _documentation/{ENTRY_FILE} (from the template, to be filled in)")
    link_skills(project, {ENTRY_FILE: master.resolve()}, [], clean, dry_run)
    write_pointers(project, names, dry_run)
    print()


def _normalize_ignore(line: str) -> str:
    """
    `/reports/` and `reports/` count as the same .gitignore entry; `reports` does not, because
    without the trailing slash git also matches files and symlinks.
    """
    return line.strip().lstrip("/")


def _find_block_end(lines: list[str], title: str) -> "int | None":
    """
    Index after the last non-blank line of the .gitignore block titled `title`, or None.

    A block is a dashed separator, `#  <title>`, a dashed separator, then entries up to the
    next separator or the end of the file.
    """
    for i in range(len(lines) - 2):
        if (SEPARATOR_RE.match(lines[i]) and SEPARATOR_RE.match(lines[i + 2])
                and lines[i + 1].lstrip("#").strip().lower() == title.lower()):
            end = i + 3
            j = end
            while j < len(lines) and not SEPARATOR_RE.match(lines[j]):
                if lines[j].strip():
                    end = j + 1
                j += 1
            return end
    return None


def update_gitignore(project: Path, dry_run: bool) -> None:
    """
    Step 7: adds the GITIGNORE_ENTRIES that <project>/.gitignore lacks, under its `self` block,
    and the entry files at the root (`/AGENTS.md`: only there, not in subfolders).

    An entry already anywhere in the file is not added again. Missing entries go after the
    block's last line; without the block, a new one is put at the top of the file. Line
    endings (CRLF or LF) are kept; nothing existing is changed.
    """
    path = project / ".gitignore"
    print(f"{'[DRY RUN] ' if dry_run else ''}gitignore {path}:")
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    newline = "\r\n" if "\r\n" in text else "\n"
    lines = text.splitlines()
    present = {_normalize_ignore(l) for l in lines if l.strip() and not l.lstrip().startswith("#")}
    wanted = GITIGNORE_ENTRIES + tuple(f"/{name}" for name in entry_names(project))
    missing = [e for e in wanted if _normalize_ignore(e) not in present]
    for entry in wanted:
        if entry not in missing:
            print(f"  [OK]       {entry}")
    if not missing:
        print()
        return

    end = _find_block_end(lines, GITIGNORE_BLOCK_TITLE)
    if end is None:
        block = [GITIGNORE_SEPARATOR, f"#               {GITIGNORE_BLOCK_TITLE}", GITIGNORE_SEPARATOR, ""]
        lines = block + missing + ([""] if lines else []) + lines
        where = f"new `{GITIGNORE_BLOCK_TITLE}` block at the top"
    else:
        lines = lines[:end] + missing + lines[end:]
        where = f"`{GITIGNORE_BLOCK_TITLE}` block"
    for entry in missing:
        print(f"  [{'WOULD ADD' if dry_run else 'ADDED'}] {entry} ({where})")
    if not dry_run:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(newline.join(lines) + newline)
    print()


def add_write_exceptions(project: Path, dry_run: bool) -> None:
    """
    Step 8: adds each of WRITE_EXCEPTIONS that <project>/.claude/write-exceptions.json lacks.

    An entry with the same path stays as it is, also when its mode or types were changed by
    hand. A file that can't be read is reported and left alone. The file is the one list of
    the project's exceptions, so the user can check there what the agent may write.
    """
    path = project / ".claude" / EXCEPTIONS_FILE
    print(f"{'[DRY RUN] ' if dry_run else ''}write exceptions {path}:")
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        entries = data.setdefault("writable_links", [])
        present = {entry["path"].strip("/") for entry in entries}
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"  [SKIP]     cannot read it ({type(exc).__name__}: {exc}), not touching it\n")
        return
    missing = [entry for entry in WRITE_EXCEPTIONS if entry["path"] not in present]
    for entry in entries:
        print(f"  [OK]       {entry['path']} ({entry.get('mode')})")
    for entry in missing:
        print(f"  [{'WOULD ADD' if dry_run else 'ADDED'}] {entry['path']} ({entry['mode']})")
    if missing and not dry_run:
        entries.extend(missing)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print()


def main() -> int:
    # 1. no arguments: explain and stop
    if len(sys.argv) == 1:
        print(__doc__.strip())
        return 0
    args = parse_args()
    clean = args.mode == "clean"

    # 2. find the folders, then the skills (shared first, private on top)
    shared, private, targets = resolve_paths(args)
    if not shared.is_dir():
        print(f"Error: shared skills folder not found: {shared}\n"
              f"Run from the project root, or pass --project / --shared.", file=sys.stderr)
        return 1
    outer = args.project.expanduser().resolve() / "_documentation" / OUTER_DIRNAME
    skills = collect_skills(shared, private)
    add_outer_skills(skills, outer)
    sources = [s.resolve() for s in (shared, private, outer) if s.is_dir()]

    # 3. per target: clear old links, then link every skill
    for target in targets:
        print(f"{'[DRY RUN] ' if args.dry_run else ''}{args.mode} {target}:")
        clear_links(target, skills, sources, clean, args.dry_run)
        link_skills(target, skills, sources, clean, args.dry_run)
        print()

    # 4. the agents, for Claude Code only
    project = args.project.expanduser().resolve()
    link_agents(project, shared, private, sources, clean, args.dry_run)

    # 5. Claude Code settings: the hook that enforces the safeguard skills
    link_settings(project, shared, clean, args.dry_run)

    # 6. the project's standard root folders, then their .gitignore lines
    make_root_folders(project, args.dry_run)
    update_gitignore(project, args.dry_run)

    # 7. where the agent may write through a link
    add_write_exceptions(project, args.dry_run)

    # 8. the entry file agents read first, its link at the root and the files pointing to it
    make_entry_file(project, shared, clean, args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
