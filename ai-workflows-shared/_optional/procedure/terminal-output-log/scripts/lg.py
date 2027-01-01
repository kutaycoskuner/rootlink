# -----------------------------------------------------------------------------------------
#   author          : rootlink contributors
#   ai-contributors : Claude Opus 5.5 (claude-opus-5-5)
#   last update     : 2027-01-01
#   disclaimer      : Provided as is, without warranty of any kind; use at your own risk.
#                     Check outputs before relying on them.
# -----------------------------------------------------------------------------------------
"""
Runs a command and saves its full output as a timestamped log for an agent to read.

1. Runs the command in the current folder; its output appears on screen as usual and
   the user can still answer prompts (stdin is passed through).
2. Writes the same output to .temp/self_logs/<YYYYMMDD-HHMMSS>-log-<terminal>.txt,
   between a `# start` line (time, command) and an `# end` line (time, exit code).
3. Keeps the newest 10 logs and moves older ones to self_logs/old/ (never deletes).

Why: the terminal-output-log skill (SKILL.md, one folder up) lets the user say "done"
instead of pasting output; the agent reads the newest log.

Requires: Python 3.9+, standard library only.

Run:
    python lg.py <command> [args...]       e.g. python lg.py xmake -v
    python lg.py "<a> && <b>"              one quoted argument runs through the system shell
                                           (cmd.exe on Windows, /bin/sh elsewhere)
    python lg.py --term clang64 <command>  override the detected terminal name
Shorter, via the user's shell profile:
    bash:        alias lg='python /path/to/lg.py'
    PowerShell:  function lg { python C:\\path\\to\\lg.py @args }

Gotchas:
- output is copied in raw chunks, not lines, so a y/n prompt without a newline still
  shows before the user answers.
- the child writes to a pipe, not a terminal, so some tools turn colors off; the log
  is easier to read for it.
- the exit code is returned as lg's own exit code, so `lg <cmd> && next` still works.
- the scratch folder is .temp/; a project that still has only the older _temp/ keeps
  using it, and the [lg] line at the end names the folder actually written to.
- commands are looked up with shutil.which first: on Windows, tools installed as .cmd
  launchers (e.g. MSYS2's xmake) aren't found by a bare name otherwise.
"""

import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# .temp/ is the current name; _temp/ is the older one, still used where it is the only one
TEMP_DIR = Path("_temp") if Path("_temp").is_dir() and not Path(".temp").is_dir() else Path(".temp")
LOG_DIR = TEMP_DIR / "self_logs"
KEEP = 10


def detect_terminal() -> str:
    """Names the shell for the file name: MSYSTEM in MSYS2/Git Bash, else the OS shell."""
    msystem = os.environ.get("MSYSTEM")
    if msystem:
        return msystem.lower()
    if os.name == "nt":
        return "windows"
    return Path(os.environ.get("SHELL", "sh")).name


def new_log_path(terminal: str) -> Path:
    """Returns a log path named after now; adds -2, -3 ... so same-second runs don't overwrite."""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    path = LOG_DIR / f"{stamp}-log-{terminal}.txt"
    n = 2
    while path.exists():
        path = LOG_DIR / f"{stamp}-{n}-log-{terminal}.txt"
        n += 1
    return path


def run_logged(command: list[str], log_path: Path) -> int:
    """
    Runs the command, copying its output to the screen and the log as it arrives.

    Returns:
        The command's exit code; 127 if it couldn't be started.
    """
    # one argument with spaces (e.g. "a && b") needs the shell to split it
    use_shell = len(command) == 1 and " " in command[0]
    shown = command[0] if use_shell else subprocess.list2cmdline(command)
    if not use_shell:
        # Windows only starts .exe by bare name; which() also finds .cmd/.bat launchers via PATHEXT
        resolved = shutil.which(command[0])
        if resolved:
            command = [resolved, *command[1:]]

    last = b"\n"    # last byte written, so the end line starts on its own line

    with open(log_path, "wb") as log:
        def emit(data: bytes) -> None:
            nonlocal last
            sys.stdout.buffer.write(data)
            sys.stdout.buffer.flush()
            log.write(data)
            log.flush()
            last = data[-1:]

        emit(f"# start: {datetime.now():%Y-%m-%d %H:%M:%S}  cmd: {shown}\n".encode())
        try:
            proc = subprocess.Popen(command[0] if use_shell else command,
                                    shell=use_shell,
                                    stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT)
        except OSError as error:
            emit(f"lg: cannot start command: {error}\n".encode())
            code = 127
        else:
            # read whatever is available, not whole lines, so prompts show immediately
            while chunk := os.read(proc.stdout.fileno(), 4096):
                emit(chunk)
            code = proc.wait()
        if last not in (b"\n", b"\r"):
            emit(b"\n")
        emit(f"# end: {datetime.now():%Y-%m-%d %H:%M:%S}  exit: {code}\n".encode())
    return code


def rotate_logs() -> None:
    """Moves all but the newest KEEP logs into old/; newest by modified time."""
    logs = sorted(LOG_DIR.glob("*-log-*.txt"), key=lambda p: p.stat().st_mtime, reverse=True)
    old_dir = LOG_DIR / "old"
    for path in logs[KEEP:]:
        shutil.move(str(path), str(old_dir / path.name))


def main() -> int:
    """
    1. read the arguments (no command: print usage, do nothing)
    2. create the log folders
    3. run the command with logging
    4. keep the newest 10 logs
    """
    args = sys.argv[1:]
    terminal = detect_terminal()
    if len(args) >= 2 and args[0] == "--term":
        terminal, args = args[1].lower(), args[2:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__.strip().split("Gotchas:")[0])
        return 0

    (LOG_DIR / "old").mkdir(parents=True, exist_ok=True)
    log_path = new_log_path(terminal)
    code = run_logged(args, log_path)
    rotate_logs()
    print(f"[lg] {log_path.as_posix()}  (exit {code})", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
