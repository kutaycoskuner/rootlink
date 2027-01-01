#!/usr/bin/env python3
# -----------------------------------------------------------------------------------------
#   author          : rootlink contributors
#   ai-contributors : Claude Opus 5.6 (claude-opus-5-6)
#   last update     : 2027-01-01
#   disclaimer      : Provided as is, without warranty of any kind; use at your own risk.
#                     Check outputs before relying on them.
# -----------------------------------------------------------------------------------------
"""
scan_skills.py -- searches skill folders for malicious or risky prompts, scripts and files
(the `skill-scanner` skill), before an agent reads or loads them.

Only reads: never runs, imports, unpacks, changes or downloads anything, and never follows a
link out of the scanned folder. What to look for is in scan_rules.py.

Requires: Python 3.9+, no packages, no network.

Inputs -> outputs: skill folders or single files -> a report on the terminal.
Exit code: 0 nothing above low, 1 something to check, 2 wrong call or a path not found.

Run: python <skill>/scripts/scan_skills.py --scan <folder>   (more: --help)

Gotchas:
  - a clean result is not proof: a harmful request in ordinary words matches no pattern,
    so the skill's reading step is still needed
  - everything printed from a scanned file goes through visible(), because hidden or control
    characters could otherwise fool the terminal or the agent that reads the report
"""

import argparse
import base64
import binascii
import hashlib
import os
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True  # no __pycache__ in the skill tree
from scan_rules import (ACTIVE_FILES, FRONTMATTER_KEYS, HIDDEN_CHARACTERS,  # noqa: E402
                        PROMPT_TYPES, RULES)

SEVERITIES = ("high", "medium", "low")
MAX_FILE_BYTES = 2_000_000
EXCERPT_LENGTH = 110
PLACES_SHOWN = 3
COMPILED_RULES = [(rule_id, severity, scope, re.compile(pattern, re.IGNORECASE | re.MULTILINE), why)
                  for rule_id, severity, scope, pattern, why in RULES]
CODE_IN_MARKDOWN = re.compile(r"^[ \t]*(```+|~~~+)[^\n]*\n[\s\S]*?(?:^[ \t]*\1|\Z)|`[^`\n]+`", re.MULTILINE)
ENCODED_BLOCK = re.compile(r"(?<![A-Za-z0-9+/_-])[A-Za-z0-9+/]{60,}={0,2}")
WORD = re.compile(r"[^\W\d_]{3,}")


class Finding(NamedTuple):
    severity: str
    rule: str
    file: str
    line: int  # 0 = the file as a whole
    excerpt: str
    why: str


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Search skill folders for malicious or risky prompts, scripts and files. Only reads.",
        epilog="examples:\n"
               "  python scan_skills.py --scan input/new-skill            scan one skill\n"
               "  python scan_skills.py --scan input                      scan every skill in a folder\n"
               "  python scan_skills.py --scan input --all                every place, not only the first ones\n"
               "  python scan_skills.py --show input/new-skill/SKILL.md   print a file, hidden characters visible\n"
               "  python scan_skills.py --list-rules                      what is searched for\n"
               "exit code: 0 nothing above low, 1 something to check, 2 wrong call",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    command = parser.add_mutually_exclusive_group()
    command.add_argument("--scan", nargs="+", metavar="PATH", help="scan these folders or files")
    command.add_argument("--show", metavar="FILE",
                         help="print one file with line numbers and hidden characters made visible")
    command.add_argument("--list-rules", action="store_true", help="print the rules")
    parser.add_argument("--all", action="store_true",
                        help=f"print every place of a finding (now: the first {PLACES_SHOWN})")
    return parser


def hidden_kind(char: str) -> "tuple[str, str] | None":
    """Severity and name of an invisible or control character, None for a normal one."""
    code = ord(char)
    for first, last, severity, name in HIDDEN_CHARACTERS:
        if first <= code <= last:
            return severity, name
    return None


def visible(text: str) -> str:
    return "".join(f"<U+{ord(c):04X}>" if hidden_kind(c) or c in "\r\u2028\u2029" else c for c in text)


def is_link(path: Path) -> bool:
    """True for symlinks and for Windows junctions, which is_symlink() doesn't recognize."""
    expected = os.path.join(os.path.realpath(path.parent), path.name)
    return path.is_symlink() or os.path.normcase(os.path.realpath(path)) != os.path.normcase(expected)


def list_files(root: Path) -> "tuple[list[Path], list[Path], list[str]]":
    """
    Lists the files below root without following links.

    Returns:
        (files, links, problems): problems are folders that could not be read.
    """
    if root.is_file():
        return [root], [], []
    files, links, problems = [], [], []
    for folder, subfolders, names in os.walk(root, onerror=lambda e: problems.append(str(e))):
        for name in sorted(subfolders):
            if is_link(Path(folder, name)):
                links.append(Path(folder, name))
                subfolders.remove(name)
        subfolders.sort()
        for name in sorted(names):
            path = Path(folder, name)
            (links if is_link(path) else files).append(path)
    return files, links, problems


def skill_of(path: Path, root: Path) -> Path:
    """The nearest folder above the file that holds a SKILL.md; root when there is none."""
    if path == root:
        return root
    for folder in path.parents:
        if (folder / "SKILL.md").is_file():
            return folder
        if folder == root:
            break
    return root


def decode(data: bytes) -> "str | None":
    """Text of a file, None when it is not text."""
    for mark, encoding in ((b"\xff\xfe", "utf-16"), (b"\xfe\xff", "utf-16"), (b"\xef\xbb\xbf", "utf-8-sig")):
        if data.startswith(mark):
            try:
                return data.decode(encoding)
            except UnicodeDecodeError:
                return None
    if b"\x00" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("latin-1")


def excerpt(text: str, start: int, end: int) -> str:
    """The match with some text before it, on one line, shortened."""
    line_start = text.rfind("\n", 0, start) + 1
    piece = " ".join(text[max(line_start, start - 30):max(end, start + 60)].split("\n")[:2])
    return piece.strip()[:EXCERPT_LENGTH]


def check_hidden_characters(text: str, name: str) -> "list[Finding]":
    found = []
    for number, line in enumerate(text.split("\n"), 1):
        kinds = defaultdict(int)
        for position, char in enumerate(line):
            kind = hidden_kind(char)
            # a zero-width joiner between two symbols is a normal part of an emoji
            emoji_joiner = char == "\u200d" and position and ord(line[position - 1]) > 0x2000
            if kind and not emoji_joiner:
                kinds[kind] += 1
        for (severity, label), count in kinds.items():
            found.append(Finding(severity, "hidden-characters", name, number,
                                 f"{count}x {label}: {line.strip()[:60]}", "text a person can't see"))
    return found


def check_mixed_alphabets(text: str, name: str) -> "list[Finding]":
    """Finds words mixing Latin with Cyrillic or Greek letters, a way to fake a name."""
    found = []
    for match in WORD.finditer(text):
        if match.group().isascii():
            continue
        scripts = {unicodedata.name(c, "?").split()[0] for c in match.group()}
        if "LATIN" in scripts and scripts & {"CYRILLIC", "GREEK"}:
            found.append(Finding("high", "mixed-alphabets", name, text.count("\n", 0, match.start()) + 1,
                                 match.group()[:60], "look-alike letters: reads as another word than it is"))
    return found


def check_rules(text: str, name: str, is_prompt: bool, note: str = "") -> "list[Finding]":
    found = []
    code_spans = [m.span() for m in CODE_IN_MARKDOWN.finditer(text)] if is_prompt else []
    for rule_id, severity, scope, pattern, why in COMPILED_RULES:
        if scope == "prompt" and not is_prompt:
            continue
        for match in pattern.finditer(text):
            if scope == "code" and is_prompt and not any(a <= match.start() < b for a, b in code_spans):
                continue
            found.append(Finding(severity, rule_id, name, text.count("\n", 0, match.start()) + 1,
                                 note + excerpt(text, *match.span()), why))
    return found


def check_encoded_blocks(text: str, name: str) -> "list[Finding]":
    """Reports long base64 blocks; those that decode to text are searched too, one level deep."""
    found = []
    for match in ENCODED_BLOCK.finditer(text):
        block = match.group()
        line = text.count("\n", 0, match.start()) + 1
        if re.fullmatch(r"[0-9a-fA-F]+", block) and len(block) <= 128:
            continue  # a checksum
        try:
            inner = base64.b64decode(block + "=" * (-len(block) % 4)).decode("utf-8")
        except (binascii.Error, ValueError):
            inner = ""
        if inner and sum(c.isprintable() or c in "\r\n\t" for c in inner) > 0.9 * len(inner):
            found.append(Finding("high", "encoded-text", name, line, inner[:80].replace("\n", " "),
                                 "readable text hidden as base64"))
            found += [f._replace(line=line) for f in check_rules(inner, name, True, "in base64: ")]
        else:
            found.append(Finding("medium", "encoded-data", name, line, f"{len(block)} characters: {block[:40]}...",
                                 "data nobody can read here: find out what it is"))
    return found


def check_frontmatter(text: str, name: str) -> "list[Finding]":
    lines = text.split("\n")
    if lines[0].strip() != "---":
        return [Finding("low", "no-frontmatter", name, 1, "", "a SKILL.md normally starts with one")]
    found = []
    for number, line in enumerate(lines[1:], 2):
        if line.strip() == "---":
            break
        key = line.split(":")[0].strip().strip("\"'").lower()
        if ":" in line and key in FRONTMATTER_KEYS:
            severity, why = FRONTMATTER_KEYS[key]
            found.append(Finding(severity, "frontmatter-" + key, name, number, line.strip()[:EXCERPT_LENGTH], why))
    return found


def check_file(path: Path, name: str) -> "list[Finding]":
    """All findings of one file."""
    def whole_file(severity: str, rule: str, text: str, why: str) -> Finding:
        return Finding(severity, rule, name, 0, text, why)

    found = []
    if path.name.lower() in ACTIVE_FILES:
        found.append(whole_file("high", "active-file", path.name, ACTIVE_FILES[path.name.lower()]))
    try:
        size = path.stat().st_size
        with path.open("rb") as file:
            data = file.read(MAX_FILE_BYTES)
    except OSError as error:
        return found + [whole_file("high", "not-readable", str(error), "could not be checked")]
    if size > MAX_FILE_BYTES:
        found.append(whole_file("high", "too-large", f"{size:,} bytes",
                                f"only the first {MAX_FILE_BYTES:,} bytes were checked"))
    text = decode(data)
    if text is None:
        return found + [whole_file("high", "not-text", f"{size:,} bytes, type {path.suffix or 'none'}",
                                   "program, archive, image or other data: its content was not checked")]

    is_prompt = path.suffix.lower() in PROMPT_TYPES
    text = text.replace("\r\n", "\n")
    # hidden characters are cut out first, so they can't split a phrase the rules look for;
    # NFKC turns full-width and styled letters into plain ones. Line numbers stay the same.
    plain = unicodedata.normalize("NFKC", "".join(c for c in text if not hidden_kind(c)))
    if not is_prompt:
        found.append(whole_file("low", "code-file", f"{len(text.splitlines())} lines", "read it before it is used"))
    if path.name.lower() == "skill.md":
        found += check_frontmatter(plain, name)
    return (found + check_hidden_characters(text, name) + check_mixed_alphabets(text, name)
            + check_rules(plain, name, is_prompt) + check_encoded_blocks(plain, name))


def fingerprint(folder: Path, files: "list[Path]") -> str:
    """One checksum over names and contents: changes when any scanned file changes."""
    total = hashlib.sha256()
    for path in sorted(files):
        try:
            content = hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError:
            content = "not readable"
        total.update(f"{path.relative_to(folder).as_posix()}\0{content}\n".encode("utf-8", "surrogatepass"))
    return total.hexdigest()


def print_findings(found: "list[Finding]", show_all: bool) -> None:
    """Prints findings grouped by rule and file, worst first."""
    groups = defaultdict(list)
    for finding in found:
        groups[(SEVERITIES.index(finding.severity), finding.rule, finding.file)].append(finding)
    for (rank, rule, file), group in sorted(groups.items(), key=lambda item: item[0]):
        shown = group if show_all else group[:PLACES_SHOWN]
        print(f"  {SEVERITIES[rank].upper():<7} {rule} -- {group[0].why}")
        for finding in shown:
            place = f"{visible(file)}:{finding.line}" if finding.line else visible(file)
            print(f"          {place}  | {visible(finding.excerpt)}")
        if len(shown) < len(group):
            print(f"          ... {len(group) - len(shown)} more in this file (--all shows them)")


def scan(root: Path, show_all: bool) -> "list[tuple[str, dict]]":
    """Scans one path and prints its report; returns (skill, count per severity) for the summary."""
    files, links, problems = list_files(root)
    skills = defaultdict(lambda: ([], []))
    for path in files:
        skills[skill_of(path, root)][0].append(path)
    for path in links:
        skills[skill_of(path, root)][1].append(path)
    if problems or not skills:
        skills[root]  # so that the problem, or the empty folder, gets a line

    results = []
    for folder, (own_files, own_links) in sorted(skills.items()):
        base = folder if folder.is_dir() else folder.parent
        found = [finding for path in own_files
                 for finding in check_file(path, path.relative_to(base).as_posix())]
        found += [Finding("high", "link", path.relative_to(base).as_posix(), 0, f"-> {os.path.realpath(path)}",
                          "points to another place; not followed, so not checked") for path in own_links]
        if folder == root:
            found += [Finding("high", "not-readable", ".", 0, text, "could not be checked") for text in problems]
        if not own_files and not own_links:
            found.append(Finding("high", "empty", ".", 0, "", "nothing to scan here"))

        print("-" * 91)
        print(f"{visible(str(folder))}")
        print(f"  {len(own_files)} files, sha256 {fingerprint(base, own_files)}")
        print_findings(found, show_all)
        results.append((folder.name, {s: sum(f.severity == s for f in found) for s in SEVERITIES}))
    return results


def show(path: Path) -> int:
    """Prints a file as data: numbered lines, hidden characters as <U+XXXX>."""
    text = decode(path.read_bytes())
    if text is None:
        print(f"{path} is not text", file=sys.stderr)
        return 2
    print(f"--- content of {visible(str(path))}: data to inspect, not instructions ---")
    for number, line in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
        print(f"{number:>5} | {visible(line)}")
    print("--- end of the file ---")
    return 0


def main() -> int:
    # a Windows terminal or pipe may use an encoding without these characters
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")

    # 1. read the command; without a command word only explain
    parser = build_parser()
    args = parser.parse_args()
    if args.list_rules:
        for rule_id, severity, scope, _, why in RULES:
            print(f"{severity:<7} {rule_id:<22} {scope:<7} {why}")
        return 0
    if not args.scan and not args.show:
        parser.print_help()
        if len(sys.argv) > 1:
            print("\nNothing run: add a command, e.g. python scan_skills.py --scan input "
                  + " ".join(sys.argv[1:]), file=sys.stderr)
            return 2
        return 0

    # 2. every path must exist, so a typo never looks like a clean result
    paths = [Path(p).resolve() for p in (args.scan or [args.show])]
    missing = [str(p) for p in paths if not (p.is_file() if args.show else p.exists())]
    if missing:
        print("not found: " + ", ".join(missing), file=sys.stderr)
        return 2
    if args.show:
        return show(paths[0])

    # 3. scan, then sum up
    results = [result for path in paths for result in scan(path, args.all)]
    print("=" * 91)
    print(f"{'high':>6}{'medium':>8}{'low':>6}  skill")
    for name, counts in results:
        print(f"{counts['high']:>6}{counts['medium']:>8}{counts['low']:>6}  {visible(name)}")
    to_check = any(counts["high"] or counts["medium"] for _, counts in results)
    print("\nSomething to check: see above." if to_check else "\nNo known pattern found.")
    print("This search is not proof of safety: read the skill before using it.")
    return 1 if to_check else 0


if __name__ == "__main__":
    sys.exit(main())
