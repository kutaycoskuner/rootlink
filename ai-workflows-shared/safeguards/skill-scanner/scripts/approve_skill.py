#!/usr/bin/env python3
# -----------------------------------------------------------------------------------------
#   author          : rootlink contributors
#   ai-contributors : Claude Opus 5.6 (claude-opus-5-6)
#   last update     : 2027-01-01
#   disclaimer      : Provided as is, without warranty of any kind; use at your own risk.
#                     Check outputs before relying on them.
# -----------------------------------------------------------------------------------------
"""
approve_skill.py -- the user's approval of a skill written by someone else (the
`skill-scanner` skill): without it, link_skills.py doesn't link the skill.

Scans the skill in <outer>/incoming/ again, asks, moves it to <outer>/approved/ and writes the
checksums of its files to <outer>/approved.json. An earlier approved version goes to
<outer>/old/; nothing is deleted.

Used by link_skills.py too: approved_skills() tells it which skills are approved and unchanged.

Requires: Python 3.9+, no packages; scan_skills.py in the same folder; a terminal, because
the answer has to come from a person.

Inputs -> outputs: <outer>/incoming/<skill>/ -> <outer>/approved/<skill>/, <outer>/approved.json.

Run (from the project root): python <skill>/scripts/approve_skill.py --approve <skill>   (more: --help)

Gotchas:
  - the checksums are compared when the linker runs, not while an agent uses the skill: a file
    changed after linking is noticed at the next linker run
  - running a skill's Python scripts can create __pycache__/, which counts as a change, because
    a planted .pyc file would run instead of the script that was read
"""

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True  # no __pycache__ in the skill tree
import scan_skills  # noqa: E402

DEFAULT_OUTER = Path("_documentation") / "ai-workflows-outer"
RECORD_NAME = "approved.json"
SKILL_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
NAME_FIELD = re.compile(r"^name:[ \t]*[\"']?([^\"'\n#]+)", re.MULTILINE)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Approve a skill written by someone else, so that link_skills.py links it.",
        epilog="examples (from the project root):\n"
               "  python approve_skill.py --list                       what is waiting, approved or changed\n"
               "  python approve_skill.py --approve new-skill          scan again, ask, then approve\n"
               "  python approve_skill.py --approve new-skill --sha256 <checksum>   only this exact content\n"
               "  python approve_skill.py --approve new-skill --dry-run             scan, change nothing",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    command = parser.add_mutually_exclusive_group()
    command.add_argument("--approve", metavar="SKILL", help="name of a folder in incoming/")
    command.add_argument("--list", action="store_true", help="show the state of every outside skill")
    parser.add_argument("--sha256", metavar="CHECKSUM", help="refuse when the skill isn't exactly what was judged")
    parser.add_argument("--outer", type=Path, default=DEFAULT_OUTER, metavar="FOLDER",
                        help=f"folder of the outside skills (now: {DEFAULT_OUTER.as_posix()})")
    parser.add_argument("--dry-run", action="store_true", help="show what would happen, change nothing")
    return parser


def checksums(folder: Path) -> "tuple[str, dict[str, str]]":
    """
    The skill's checksum as scan_skills.py prints it, and one per file.

    Raises:
        ValueError: when the folder can't be vouched for: links, unreadable or no files, or a
            second skill inside, whose files the scan counts separately.
    """
    folder = folder.resolve()
    files, links, problems = scan_skills.list_files(folder)
    names = [path.relative_to(folder).as_posix() for path in files]
    if links:
        raise ValueError(f"holds links: {', '.join(path.name for path in links)}")
    if problems:
        raise ValueError(f"can't be read: {problems[0]}")
    if "SKILL.md" not in names:
        raise ValueError("has no SKILL.md directly in its folder")
    if sum(name.rsplit("/", 1)[-1].lower() == "skill.md" for name in names) > 1:
        raise ValueError("holds more than one skill; give each its own folder")
    try:
        each = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in zip(names, files)}
    except OSError as error:
        raise ValueError(f"can't be read: {error}") from error
    return scan_skills.fingerprint(folder, files), each


def check_name(folder: Path) -> None:
    """Raises ValueError when the skill calls itself something else, e.g. like one of the user's own."""
    text = scan_skills.decode((folder / "SKILL.md").read_bytes()) or ""
    match = NAME_FIELD.search(text)
    own_name = match.group(1).strip() if match else ""
    if own_name != folder.name:
        raise ValueError(f"is named '{scan_skills.visible(own_name)}' in its SKILL.md; the folder must have the same name")


def load_record(outer: Path) -> dict:
    """The approvals: skill name -> {sha256, approved, findings, files}."""
    file = outer / RECORD_NAME
    return json.loads(file.read_text(encoding="utf-8"))["skills"] if file.is_file() else {}


def _folders(parent: Path) -> "list[Path]":
    return sorted(path for path in parent.iterdir() if path.is_dir()) if parent.is_dir() else []


def approved_skills(outer: Path) -> "tuple[dict[str, Path], list[str]]":
    """
    Finds the skills that may be linked.

    Returns:
        (skills, notes): name -> folder for each skill in approved/ that is exactly as it was
        approved; notes has one line for every other skill, with the reason.
    """
    skills, notes = {}, []
    try:
        record = load_record(outer)
    except (OSError, ValueError, KeyError, TypeError) as error:
        return {}, [f"[BLOCKED]  all: cannot read {RECORD_NAME} ({type(error).__name__}: {error})"]
    for folder in _folders(outer / "approved"):
        name = folder.name
        if name not in record:
            notes.append(f"[BLOCKED]  {name}: never approved; move it to incoming/ and scan it")
            continue
        try:
            total, files = checksums(folder)
            check_name(folder)
        except (ValueError, OSError) as error:
            notes.append(f"[BLOCKED]  {name}: {error}")
            continue
        if total != record[name].get("sha256"):
            known = record[name].get("files", {})
            changed = sorted(f for f in known.keys() | files.keys() if known.get(f) != files.get(f))
            notes.append(f"[BLOCKED]  {name}: changed since it was approved ({', '.join(changed[:5])}"
                         f"{' ...' if len(changed) > 5 else ''}); move it to incoming/ and scan it again")
            continue
        skills[name] = folder.resolve()
    for folder in _folders(outer / "incoming"):
        notes.append(f"[WAITING]  {folder.name}: in incoming/, not scanned and approved yet")
    return skills, notes


def approve(outer: Path, name: str, expected: "str | None", dry_run: bool) -> int:
    """Scans, asks and approves one skill; returns the exit code."""
    source = outer / "incoming" / name
    target = outer / "approved" / name
    if not SKILL_NAME.fullmatch(name) or not source.is_dir():
        print(f"no skill '{name}' in {outer / 'incoming'}", file=sys.stderr)
        return 2

    # 1. what can't be vouched for is refused, whatever the user would answer
    try:
        total, files = checksums(source)
        check_name(source)
        record = load_record(outer)
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(f"refused: {name} {error}", file=sys.stderr)
        return 1
    if expected and expected.lower() != total:
        print(f"refused: {name} is not what was judged\n  judged {expected}\n  now    {total}", file=sys.stderr)
        return 1

    # 2. show the scan, then let the user decide
    findings = scan_skills.scan(source.resolve(), show_all=False)[0][1]
    print("=" * 91)
    print(f"{name}: {findings['high']} high, {findings['medium']} medium, {findings['low']} low findings")
    if target.exists():
        print(f"an approved {name} exists; it would move to old/ and be replaced")
    if dry_run:
        print("dry run: nothing changed")
        return 0
    if not sys.stdin.isatty():
        print("refused: run this in a terminal yourself, the approval has to come from a person", file=sys.stderr)
        return 1
    if input("Approve it, so agents will follow and run it? Type yes: ").strip().lower() != "yes":
        print("not approved, nothing changed")
        return 1

    # 3. move it, and record it only when it is still the content that was shown
    try:
        if target.exists():
            old = outer / "old" / f"{name}-{datetime.now():%Y%m%d-%H%M%S}"
            old.parent.mkdir(exist_ok=True)
            target.rename(old)
            print(f"earlier version moved to old/{old.name}")
        target.parent.mkdir(exist_ok=True)
        source.rename(target)
        if checksums(target)[0] != total:
            raise ValueError("it changed while you were answering")
        record[name] = {"sha256": total, "approved": f"{datetime.now():%Y-%m-%d}", "findings": findings, "files": files}
        (outer / RECORD_NAME).write_text(json.dumps({"skills": record}, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError) as error:
        print(f"not approved: {error}", file=sys.stderr)
        return 1
    print(f"approved: {name}. Now run link_skills.py update to link it.")
    return 0


def main() -> int:
    # a Windows terminal or pipe may use an encoding without some characters of a scanned file
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")

    # 1. read the command; without a command word only explain
    parser = build_parser()
    args = parser.parse_args()
    if not args.approve and not args.list:
        parser.print_help()
        if len(sys.argv) > 1:
            print("\nNothing run: add a command, e.g. python approve_skill.py --list "
                  + " ".join(sys.argv[1:]), file=sys.stderr)
            return 2
        return 0
    if not args.outer.is_dir():
        print(f"no folder at {args.outer}: run from the project root, after link_skills.py update", file=sys.stderr)
        return 2

    # 2. do it
    if args.approve:
        return approve(args.outer, args.approve, args.sha256, args.dry_run)
    skills, notes = approved_skills(args.outer)
    for name in skills:
        print(f"[APPROVED] {name}")
    print("\n".join(notes) if notes else "nothing waiting or blocked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
