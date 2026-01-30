#!/usr/bin/env python3
"""
Huginn — Scout Launcher (Public)

Menu-based runner for BTW/Huginn scouts.
- Add new scouts by editing the SCOUTS list.
- Each scout is executed as a separate Python process.
- Output is whatever the scout prints + whatever it writes to ./out (or its own out path).
"""

import os
import sys
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SCOUTS_DIR = ROOT / "scouts"

# Add new scouts here (filename, display_name)
SCOUTS = [
    ("github_helpwanted.py", "GitHub — Help Wanted (latest)"),
]


def clear():
    # Simple cross-platform clear (works fine on Ubuntu GNOME terminal)
    os.system("clear" if os.name != "nt" else "cls")


def list_scouts():
    rows = []
    for i, (fname, label) in enumerate(SCOUTS, 1):
        fpath = SCOUTS_DIR / fname
        status = "OK" if fpath.exists() else "MISSING"
        rows.append((i, label, fname, status))
    return rows


def run_scout(fname: str) -> int:
    fpath = SCOUTS_DIR / fname
    if not fpath.exists():
        print(f"[ERROR] Scout not found: {fpath}")
        return 2

    # Run as a subprocess so each scout stays independent.
    # Unbuffered (-u) prevents the "freezes then dumps output" feeling.
    cmd = [sys.executable, "-u", str(fpath)]
    print(f"\n--- running: {fname} ---\n")
    try:
        return subprocess.call(cmd, cwd=str(ROOT))
    except KeyboardInterrupt:
        print("\n[INTERRUPTED]")
        return 130


def main():
    while True:
        clear()
        print("Huginn — Scout Launcher")
        print("Type the number to run a scout. Type /exit to quit.\n")

        rows = list_scouts()
        for i, label, fname, status in rows:
            print(f"  {i}) {label}")
            print(f"     file: scouts/{fname}   [{status}]")

        print("\nCommands:")
        print("  r     refresh")
        print("  /exit quit\n")

        choice = input("Select: ").strip()

        if choice.lower() in ("/exit", "exit", "quit"):
            print("Bye.")
            return

        if choice.lower() in ("r", "refresh"):
            continue

        if choice.isdigit():
            n = int(choice)
            if 1 <= n <= len(SCOUTS):
                fname, _label = SCOUTS[n - 1]
                code = run_scout(fname)
                print(f"\n--- exit code: {code} ---")
                input("\nPress ENTER to return to menu...")
                continue

        print("\nInvalid choice.")
        input("Press ENTER...")


if __name__ == "__main__":
    main()
