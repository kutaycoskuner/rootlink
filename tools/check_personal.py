#!/usr/bin/env python3
# -----------------------------------------------------------------------------------------
#   author          : rootlink contributors
#   ai-contributors : Claude Opus 5.6 (claude-opus-5-6)
#   last update     : 2027-01-01
#   disclaimer      : Provided as is, without warranty of any kind; use at your own risk.
#                     Check outputs before relying on them.
# -----------------------------------------------------------------------------------------
"""
check_personal.py -- finds personal data and likely secrets in this repository before it is
published or shared.

Looks at every file git would publish (tracked, plus new files that aren't ignored) for
  - your own words: one per line in personal-words.txt (gitignored; see personal-words.txt.example)
  - home folder paths with a user name, e-mail addresses, private keys and common token shapes
  - project notes: any folder in projects/ other than _blank

Requires: Python 3.9+, git on PATH. Only reads.
Run: python tools/check_personal.py --run     exit code 0 clean, 1 something found, 2 wrong call

Gotchas:
  - it knows patterns, not meaning: a clean result doesn't replace reading the diff
  - it sees the files as they are now, not old commits; data committed once stays in the history
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORDS_FILE = ROOT / "personal-words.txt"
PLACEHOLDER_USERS = {"me", "you", "user", "username", "name", "jane", "public", "runner"}
PATTERNS = {
    "home path": re.compile(r"(?:[A-Za-z]:[\\/]+Users|(?<![\w.])/(?:home|Users|c/Users))[\\/]+(\w[\w.-]*)", re.I),
    "e-mail": re.compile(r"[\w.+-]+@(?!example\.)[\w-]+\.[A-Za-z]{2,}\b"),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "token": re.compile(r"\b(?:gh[pousr]_\w{20,}|github_pat_\w{20,}|sk-[\w-]{20,}|AKIA[0-9A-Z]{16}|xox[abprs]-[\w-]{10,})"),
}


def published_files() -> list[Path]:
    """Files git tracks or would add, without the ignored ones."""
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-co", "--exclude-standard", "-z", "--", "."],
                         capture_output=True, check=True).stdout.decode("utf-8")
    return [ROOT / name for name in sorted(set(out.split("\0"))) if name]


def own_words() -> list[str]:
    if not WORDS_FILE.is_file():
        return []
    lines = (line.strip() for line in WORDS_FILE.read_text(encoding="utf-8").splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def check_text(text: str, words: list[str]) -> list[tuple[int, str]]:
    """(line number, kind) per finding; the found text itself is not returned, it may be a secret."""
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        lowered = line.lower()
        found += [(number, f"own word #{i}") for i, word in enumerate(words, 1) if word.lower() in lowered]
        for kind, pattern in PATTERNS.items():
            for match in pattern.finditer(line):
                if kind != "home path" or match.group(1).lower() not in PLACEHOLDER_USERS:
                    found.append((number, kind))
    return found


def main() -> int:
    # 1. no command word: explain and stop
    parser = argparse.ArgumentParser(description="Find personal data in this repository before publishing it.",
                                     epilog="example:\n  python tools/check_personal.py --run",
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", action="store_true", help="check every file git would publish")
    if not parser.parse_args().run:
        parser.print_help()
        return 0

    # 2. collect the files and the user's own words
    try:
        files = published_files()
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"cannot ask git for the files ({exc}); run this in a git repository", file=sys.stderr)
        return 2
    words = own_words()

    # 3. check names and contents
    findings, skipped = [], []
    for path in files:
        rel = path.relative_to(ROOT)
        parts = rel.parts
        if parts[0] == "projects" and len(parts) > 2 and parts[1] != "_blank":
            findings.append(f"{rel.as_posix()}: project notes")
        findings += [f"{rel.as_posix()}: {kind} in the file name" for _, kind in check_text(rel.as_posix(), words)]
        if not path.is_file():
            continue  # deleted but still tracked, or a link to a folder
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            skipped.append(rel.as_posix())
            continue
        findings += [f"{rel.as_posix()}:{number}: {kind}" for number, kind in check_text(text, words)]

    # 4. report
    for line in findings:
        print(line)
    for name in skipped:
        print(f"not checked, not a text file: {name}")
    if not words:
        print(f"note: no {WORDS_FILE.name}, so your own names and words were not searched")
    print(f"{len(findings)} finding(s) in {len(files)} files, {len(words)} own word(s), {len(skipped)} not checked")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
