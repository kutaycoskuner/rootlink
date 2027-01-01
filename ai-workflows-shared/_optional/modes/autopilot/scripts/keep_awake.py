#!/usr/bin/env python3
# -----------------------------------------------------------------------------------------
#   author          : rootlink contributors
#   ai-contributors : Claude Opus 5.6 (claude-opus-5-6)
#   last update     : 2027-01-01
#   disclaimer      : Provided as is, without warranty of any kind; use at your own risk.
#                     Check outputs before relying on them.
# -----------------------------------------------------------------------------------------
"""
keep_awake.py -- keeps a Windows PC and its screen on for a limited time (the `autopilot`
skill), so an unattended run isn't cut off by sleep.

Asks Windows for "system and display required" until the time is up, then exits. The screen
is included because on PCs with Modern Standby the screen turning off is what starts standby.
No power setting is changed: Windows drops the request when this process ends, also when it
crashes or is stopped.

Requires: Windows, Python 3.9+, no packages, no administrator rights.
Run: python <skill>/scripts/keep_awake.py --run --minutes 120   (more: --help)

Gotchas:
  - the screen saver doesn't start either, so the PC doesn't lock by itself: lock with Win+L
  - while locked, Windows may use its own screen timeout (VIDEOCONLOCK) and ignore the
    request; set that to 0 once if the PC has to stay awake while locked
  - it can't stop standby started by the power button, the lid or an empty battery
"""

import argparse
import ctypes
import sys
import time
from datetime import datetime, timedelta

DEFAULT_MINUTES = 60
MAX_MINUTES = 24 * 60  # a forgotten process must not keep the PC on for days

# flags of the Windows call SetThreadExecutionState
ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001
ES_DISPLAY_REQUIRED = 0x00000002


class PowerStatus(ctypes.Structure):
    """SYSTEM_POWER_STATUS, filled by GetSystemPowerStatus."""
    _fields_ = [("ac_line", ctypes.c_ubyte), ("battery_flag", ctypes.c_ubyte),
                ("battery_percent", ctypes.c_ubyte), ("saver_on", ctypes.c_ubyte),
                ("seconds_left", ctypes.c_ulong), ("seconds_full", ctypes.c_ulong)]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Keep this Windows PC and its screen on for a limited time.",
        epilog="examples:\n"
               "  python keep_awake.py --run                 keep awake for the default time\n"
               "  python keep_awake.py --run --minutes 120   keep awake for 2 hours\n"
               "stop early: Ctrl+C, or end the process",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", action="store_true", help="start keeping the PC awake")
    parser.add_argument("--minutes", type=float, default=DEFAULT_MINUTES, metavar="N",
                        help=f"how long, at most {MAX_MINUTES} (now: {DEFAULT_MINUTES})")
    return parser


def set_state(flags: int) -> int:
    """Sets this thread's power request; returns the previous one, 0 when Windows refused."""
    call = ctypes.windll.kernel32.SetThreadExecutionState
    call.argtypes, call.restype = [ctypes.c_uint], ctypes.c_uint
    return call(flags)


def on_battery() -> bool:
    status = PowerStatus()
    ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(status))
    return status.ac_line == 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if not args.run:
        parser.print_help()
        if len(sys.argv) > 1:
            print("\nNothing run: add --run to start, e.g. python keep_awake.py --run "
                  + " ".join(sys.argv[1:]), file=sys.stderr)
            return 2
        return 0
    if not 0 < args.minutes <= MAX_MINUTES:
        print(f"--minutes must be above 0 and at most {MAX_MINUTES}", file=sys.stderr)
        return 2
    if sys.platform != "win32":
        print("keep_awake.py works on Windows only", file=sys.stderr)
        return 1

    # 1. ask Windows to stay on
    wanted = ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED
    if not set_state(wanted):
        print("Windows refused the request; the PC can still go to sleep", file=sys.stderr)
        return 1

    # flush: the output is read while the process is still running in the background
    end = datetime.now() + timedelta(minutes=args.minutes)
    print(f"keeping the PC and screen on until {end:%Y-%m-%d %H:%M:%S}", flush=True)
    if on_battery():
        print("warning: running on battery; plug in the charger", flush=True)

    # 2. wait, then give the request back
    try:
        time.sleep(args.minutes * 60)
    except KeyboardInterrupt:
        print("stopped early", flush=True)
    finally:
        set_state(ES_CONTINUOUS)
    print("done: normal sleep settings apply again", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
