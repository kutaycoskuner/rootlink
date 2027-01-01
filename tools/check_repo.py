#!/usr/bin/env python3
# -----------------------------------------------------------------------------------------
#   author          : rootlink contributors
#   ai-contributors : Claude Opus 5.6 (claude-opus-5-6)
#   last update     : 2027-01-01
#   disclaimer      : Provided as is, without warranty of any kind; use at your own risk.
#                     Check outputs before relying on them.
# -----------------------------------------------------------------------------------------
"""
check_repo.py -- checks that the repository is consistent: guides, skills and scripts.

Checks:
  1. guides (README.md, docs/): every relative link and #anchor exists, and no <label> stands
     outside code, because GitHub takes it for HTML and hides it
  2. skills: all frontmatter fields in order, name = folder name, a description YAML can read,
     no longer than 400 characters; no skill name twice
  3. scripts: every .py file compiles; every .json file loads

Called by .github/workflows/check.yml, and by hand before a commit.
Requires: Python 3.9+. Only reads.
Run: python tools/check_repo.py --run     exit code 0 all fine, 1 problems found
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "ai-workflows-shared"
SKILL_FIELDS = ["name", "version", "author", "ai-contributors", "last-update", "description"]
MAX_DESCRIPTION = 400
HTML_TAGS = {"h1", "h3", "p", "br", "b", "i", "a", "sub", "img"}  # used on purpose in the README


def without_code(text: str) -> str:
    """The Markdown text with code blocks and inline code blanked, line numbers kept."""
    text = re.sub(r"^ *```.*?^ *```", lambda m: "\n" * m.group().count("\n"), text, flags=re.S | re.M)
    return re.sub(r"`[^`\n]*`", "", text)


def anchors(text: str) -> set:
    """The #anchors GitHub makes from the headings."""
    text = re.sub(r"^ *```.*?^ *```", "", text, flags=re.S | re.M)
    return {re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-") for h in re.findall(r"(?m)^#+ (.+)$", text)}


def check_guides() -> list:
    problems = []
    for file in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
        for number, line in enumerate(without_code(file.read_text(encoding="utf-8")).splitlines(), 1):
            where = f"{file.relative_to(ROOT).as_posix()}:{number}"
            for link in re.findall(r"\]\(([^)]+)\)", line):
                if re.match(r"[a-z]+:", link):
                    continue  # web address
                path, _, anchor = link.partition("#")
                target = (file.parent / path) if path else file
                if not target.exists():
                    problems.append(f"{where}: no file at {link}")
                elif anchor and anchor not in anchors(target.read_text(encoding="utf-8")):
                    problems.append(f"{where}: no heading for {link}")
            for tag in re.findall(r"</?([A-Za-z][\w-]*)[^<>]*>", line):
                if tag.lower() not in HTML_TAGS:
                    problems.append(f"{where}: <{tag} ...> is hidden on GitHub, use `code` or **bold**")
    return problems


def check_skills() -> list:
    problems, seen = [], {}
    for file in sorted(SKILLS.rglob("SKILL.md")):
        if "_templates" in file.parts:
            continue
        where, folder = file.relative_to(ROOT).as_posix(), file.parent.name
        if folder in seen:
            problems.append(f"{where}: same skill name as {seen[folder]}")
        seen[folder] = where
        parts = file.read_text(encoding="utf-8").split("---\n", 2)
        if len(parts) < 3 or parts[0]:
            problems.append(f"{where}: no frontmatter at the top")
            continue
        fields = dict(re.findall(r"(?m)^([\w-]+): (.*)$", parts[1]))
        if list(fields) != SKILL_FIELDS:
            problems.append(f"{where}: fields are {', '.join(fields)}; expected {', '.join(SKILL_FIELDS)}")
            continue
        if fields["name"] != folder:
            problems.append(f"{where}: name is {fields['name']}, the folder is {folder}")
        description = fields["description"]
        if ": " in description or " #" in description:
            problems.append(f"{where}: ': ' or ' #' in the description breaks the YAML")
        if len(description) > MAX_DESCRIPTION:
            problems.append(f"{where}: description has {len(description)} characters, at most {MAX_DESCRIPTION}")
    if not seen:
        problems.append(f"no skills found in {SKILLS.name}/")
    return problems


def check_scripts() -> list:
    problems = []
    for folder in (SKILLS, ROOT / "tools"):
        for file in sorted(folder.rglob("*.py")):
            try:
                compile(file.read_bytes(), str(file), "exec")
            except SyntaxError as exc:
                problems.append(f"{file.relative_to(ROOT).as_posix()}:{exc.lineno}: {exc.msg}")
        for file in sorted(folder.rglob("*.json")):
            try:
                json.loads(file.read_text(encoding="utf-8"))
            except ValueError as exc:
                problems.append(f"{file.relative_to(ROOT).as_posix()}: {exc}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Check guides, skills and scripts of this repository.",
                                     epilog="example:\n  python tools/check_repo.py --run",
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", action="store_true", help="run all checks")
    if not parser.parse_args().run:
        parser.print_help()
        return 0

    total = 0
    for name, check in (("guides", check_guides), ("skills", check_skills), ("scripts", check_scripts)):
        problems = check()
        total += len(problems)
        print(f"{name}: {len(problems) or 'no'} problem(s)")
        for problem in problems:
            print(f"  {problem}")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
