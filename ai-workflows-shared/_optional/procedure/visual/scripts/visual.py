#!/usr/bin/env python3
# -----------------------------------------------------------------------------------------
#   author          : rootlink contributors
#   ai-contributors : Claude Opus 5.5 (claude-opus-5-5)
#   last update     : 2027-01-01
#   disclaimer      : Provided as is, without warranty of any kind; use at your own risk.
#                     Check outputs before relying on them.
# -----------------------------------------------------------------------------------------
"""
visual.py -- moves the newest screenshots from the screenshot folder into the project's
input folder, so the agent can look at them (the `visual` skill, `/visual N`).

Steps:
  1. find every image in the source folder, subfolders included (e.g. monthly YYYY-MM)
  2. sort them by modification time, newest first, keep the first N
  3. move (cut) each into the input folder, a name already there gets a -1, -2 ... suffix;
     the input folder is the first of input/, .input/, _input/ that exists (input/ when none)
  4. print the moved files, newest first

The agent's only way into the screenshot folder (fs-access-limit): it lists images and
moves the newest N out, nothing else is read, written or deleted there.

Requires: Python 3.9+, no packages.
Run from the project root:
  python <skill>/scripts/visual.py --take 2            move the 2 newest into the input folder
  python <skill>/scripts/visual.py --take 2 --dry-run  only list what would be moved
Gotcha: a bare run only prints this help. --source overrides SOURCE for one run.
"""

import argparse
import shutil
import sys
from pathlib import Path

# set this once to the folder your capture tool saves to
SOURCE = Path.home() / "Pictures" / "Screenshots"
INPUT_FOLDERS = ("input", ".input", "_input")  # names projects use, the first existing wins
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"}


def parse_args() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Move the newest N screenshots into the input folder.",
        epilog=f"examples:\n  python visual.py --take 2\n  python visual.py --take 1 --dry-run\n"
               f"now: --source {SOURCE}  --dest {input_folder()}",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--take", type=int, metavar="N", help="move the N newest images")
    parser.add_argument("--source", type=Path, default=SOURCE, help="screenshot folder")
    parser.add_argument("--dest", type=Path, default=None,
                        help="input folder (relative to cwd; default: the existing one of " + ", ".join(INPUT_FOLDERS) + ")")
    parser.add_argument("--dry-run", action="store_true", help="list only, move nothing")
    return parser


def input_folder() -> Path:
    """The project's input folder: the first of INPUT_FOLDERS that exists, else the first name."""
    for name in INPUT_FOLDERS:
        if Path(name).is_dir():
            return Path(name)
    return Path(INPUT_FOLDERS[0])


def newest_images(source: Path, count: int) -> list[Path]:
    """Images under source, newest first, at most count."""
    images = [p for p in source.rglob("*") if p.is_file() and p.suffix.lower() in IMAGE_TYPES]
    images.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return images[:count]


def free_name(dest: Path, name: str) -> Path:
    """dest/name, or dest/<stem>-1<suffix>, -2 ... when the name is taken."""
    target = dest / name
    stem, suffix, n = target.stem, target.suffix, 1
    while target.exists():
        target = dest / f"{stem}-{n}{suffix}"
        n += 1
    return target


def main() -> int:
    parser = parse_args()
    if len(sys.argv) == 1:
        parser.print_help()
        return 0
    args = parser.parse_args()
    if args.take is None:
        parser.print_help()
        print("\nadd --take N, e.g. python visual.py --take 2", file=sys.stderr)
        return 2
    if args.take < 1:
        print("--take must be 1 or more", file=sys.stderr)
        return 2
    if not args.source.is_dir():
        print(f"source folder not found: {args.source}", file=sys.stderr)
        return 1

    dest = args.dest or input_folder()

    # 1-2. newest N images
    images = newest_images(args.source, args.take)
    if not images:
        print(f"no images in {args.source}")
        return 1
    if len(images) < args.take:
        print(f"only {len(images)} image(s) found, {args.take} asked")

    # 3-4. move and report
    if not args.dry_run:
        dest.mkdir(exist_ok=True)
    for image in images:
        target = free_name(dest, image.name)
        if args.dry_run:
            print(f"would move {image} -> {target}")
        else:
            shutil.move(str(image), str(target))
            print(f"moved {image} -> {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
