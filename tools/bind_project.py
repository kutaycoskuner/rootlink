#!/usr/bin/env python3
# -----------------------------------------------------------------------------------------
#   author          : rootlink contributors
#   ai-contributors : Claude Opus 5.6 (claude-opus-5-6)
#   last update     : 2027-01-01
#   disclaimer      : Provided as is, without warranty of any kind; use at your own risk.
#                     Check outputs before relying on them.
# -----------------------------------------------------------------------------------------
"""
bind_project.py -- connects a project to this source of truth: its notes folder and the shared skills.

Steps:
  1. check everything first; on any problem nothing is changed
  2. copy projects/_blank/ to projects/<name>/, unless that folder exists already
  3. link projects/<name>/ai-workflows-shared -> ai-workflows-shared/
  4. link <project>/_documentation            -> projects/<name>/
  5. print the linker commands to run next (they make the skills visible to the agent)

Running it again is safe: what is right already stays, and a real folder or a link to another
place is never replaced.

Requires: Python 3.9+; symlink rights (Windows: Developer Mode or an admin terminal).
Run: python tools/bind_project.py --run --project <path> [--name <name>]   (more: --help)
Gotcha: this creates symlinks, which widen what an agent may read, so a person runs it;
fs_guard.py blocks it for the agent unless --dry-run is given.
"""

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ROOT / "ai-workflows-shared"
PROJECTS = ROOT / "projects"
BLANK = PROJECTS / "_blank"
DOCS_LINK = "_documentation"
SHARED_LINK = SHARED.name  # the same name in every project
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._-]*$")  # a leading _ is kept for _blank


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Connect a project to this source of truth (notes folder and shared skills).",
        epilog="examples:\n"
               "  python tools/bind_project.py --run --project ../my-app --dry-run   show what would happen\n"
               "  python tools/bind_project.py --run --project ../my-app             do it\n"
               "  python tools/bind_project.py --run --project ../my-app --name app  other folder name in projects/",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", action="store_true", help="connect the project")
    parser.add_argument("--project", type=Path, help="the project's root folder")
    parser.add_argument("--name", help="folder name in projects/ (default: the project folder's name)")
    parser.add_argument("--dry-run", action="store_true", help="show what would happen, change nothing")
    return parser


def link_state(link: Path, target: Path) -> str:
    """`missing`, `ok`, or the reason why the link can't be made."""
    if link.is_symlink():
        same = os.path.normcase(link.resolve()) == os.path.normcase(target.resolve())
        return "ok" if same else f"{link} already links to another place: {os.readlink(link)}"
    if link.exists():
        return f"{link} is a real file or folder; move its content to {target} and remove it first"
    return "missing"


def find_problems(project: Path, name: str, links: list[tuple[Path, Path]]) -> list[str]:
    """Everything that would stop the run, so it stops before the first change."""
    problems = [f"missing in this repository: {p}" for p in (SHARED, BLANK) if not p.is_dir()]
    if not project.is_dir():
        problems.append(f"no project folder at {project}")
    elif project == ROOT or ROOT in project.parents:
        problems.append(f"{project} is inside this repository; bind a project that lies next to it")
    if not NAME_RE.match(name):
        problems.append(f"'{name}' can't be a folder name here: start with a letter or digit, no slashes")
    elif (PROJECTS / name).exists() and not (PROJECTS / name).is_dir():
        problems.append(f"{PROJECTS / name} is not a folder")
    if not problems:
        problems = [state for link, target in links
                    if (state := link_state(link, target)) not in ("ok", "missing")]
    return problems


def make_link(link: Path, target: Path, dry_run: bool) -> None:
    if link_state(link, target) == "ok":
        print(f"  [OK]      {link}")
        return
    if dry_run:
        print(f"  [WOULD LINK] {link} -> {target}")
        return
    try:
        link.symlink_to(target, target_is_directory=True)
    except OSError as exc:
        sys.exit(f"Error: cannot create the symlink {link} ({exc}).\n"
                 f"On Windows, turn on Developer Mode or use an admin terminal, then run this again.")
    print(f"  [LINKED]  {link} -> {target}")


def main() -> int:
    # 1. no command word: explain and stop
    parser = build_parser()
    args = parser.parse_args()
    if not args.run:
        parser.print_help()
        if len(sys.argv) > 1:
            print("\nNothing run: add --run to start.", file=sys.stderr)
            return 2
        return 0
    if args.project is None:
        print("--project is missing: the root folder of the project to connect", file=sys.stderr)
        return 2

    # 2. check before changing anything
    project = args.project.expanduser().resolve()
    name = args.name or project.name
    folder = PROJECTS / name
    links = [(folder / SHARED_LINK, SHARED), (project / DOCS_LINK, folder)]
    problems = find_problems(project, name, links)
    if problems:
        print("Nothing changed:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1

    # 3. the project's folder in projects/
    print(f"{'[DRY RUN] ' if args.dry_run else ''}{project.name} <-> {folder}")
    if folder.is_dir():
        print(f"  [OK]      {folder} (kept as it is)")
    elif args.dry_run:
        print(f"  [WOULD COPY] {BLANK} -> {folder}")
    else:
        shutil.copytree(BLANK, folder)
        print(f"  [COPIED]  {BLANK} -> {folder}")

    # 4. the two links
    for link, target in links:
        make_link(link, target, args.dry_run)

    # 5. what comes next
    linker = f"python {DOCS_LINK}/{SHARED_LINK}/_scripts/link_skills.py update"
    print(f"\nNext, in {project}:\n  {linker} --dry-run   preview\n  {linker}             link the skills")
    return 0


if __name__ == "__main__":
    sys.exit(main())
