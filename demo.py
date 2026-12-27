"""Replay one failure with the real checker and a disposable copy of the fixtures."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
CHECKER = ROOT / "scripts/check.py"
INPUTS = ["changes.json", "brief.txt", "summary.md"]
ERROR = "amount in brief.txt: count mismatch, stale or unexpected value"


def run(folder, expected):
    result = subprocess.run(
        [sys.executable, "-B", str(CHECKER), str(folder / "changes.json")],
        capture_output=True, timeout=30, check=False,
    )
    report = json.loads(result.stdout)
    status = "FAIL" if expected else "PASS"
    if (result.returncode != expected or report["status"] != status
            or report["errors"] != ([ERROR] if expected else [])):
        raise ValueError
    print(f"    {status}  (checker exit {result.returncode})")
    return report


def replay(folder):
    for name in INPUTS:
        source = ROOT / "examples" / name
        if source.is_symlink() or not source.is_file():
            raise ValueError
        (folder / name).write_bytes(source.read_bytes())

    target = folder / "brief.txt"
    original = target.read_bytes()
    old, new = b'Current total 1200', b'Current total 1000'
    if original.count(old) != 1:
        raise ValueError

    print("1. Original sample | 120 units x 10 = 1200 in both documents")
    run(folder, 0)
    print("2. Intentional error in a copy | brief.txt | current total 1200 -> 1000, historical units unchanged")
    target.write_bytes(original.replace(old, new))
    failed = run(folder, 1)
    print("    " + ERROR)
    amount = next(row for row in failed["checks"]
                  if row.get("file") == "brief.txt" and row.get("rule") == "amount")
    if amount["stale"] != ["2"] or amount["found"] != 0:
        raise ValueError
    print("    amount | brief.txt | stale at line 2 | expected 1200")
    print("    Review line 2 of brief.txt. Keep the historical quantity of 100.")
    print("3. Restore the original sample bytes in the copy")
    target.write_bytes(original)
    run(folder, 0)


def main():
    try:
        with tempfile.TemporaryDirectory(prefix="sample-") as scratch:
            replay(Path(scratch))
    except (OSError, ValueError, KeyError, TypeError, StopIteration, subprocess.SubprocessError):
        print("Demo stopped. Check Python, the checker and the original examples.", file=sys.stderr)
        return 2
    print("Demo OK. The middle failure was expected. Source files were left untouched.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
