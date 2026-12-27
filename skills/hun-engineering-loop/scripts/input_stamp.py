"""Compare explicitly selected working files without invoking Git or running a check."""

import argparse
import hashlib
import os
import re
import stat
from pathlib import Path


def file_state(path):
    if path.anchor or ".." in path.parts or any(p.is_symlink() for p in path.parents):
        raise ValueError("use relative paths without traversal or symlinks")
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("select regular files only")
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def stamp(paths):
    # File identity and timestamps detect concurrent edits but do not enter the stamp.
    states = {path: file_state(path) for path in sorted(set(paths))}
    total = hashlib.sha256(b"hun-engineering-loop/inputs/v1\0")
    for path, state in states.items():
        content = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                content.update(block)
        total.update(os.fsencode(path.as_posix()) + b"\0")
        total.update((state[2] & 0o111).to_bytes(1, "big"))
        total.update(content.digest())
    if any(file_state(path) != before for path, before in states.items()):
        raise ValueError("input changed during the scan")
    return total.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expect", help="Compare with an earlier stamp. Exit 1 on a mismatch.")
    parser.add_argument("paths", nargs="+", type=Path, help="Relevant non-sensitive files under cwd")
    args = parser.parse_args()
    if args.expect is not None and not re.fullmatch("[0-9a-f]{64}", args.expect):
        parser.error("expected a complete lowercase input stamp")
    try:
        current = stamp(args.paths)
    except ValueError as exc:
        parser.error(str(exc))
    except OSError as exc:
        parser.error(f"cannot read all selected inputs ({exc.strerror})")
    if args.expect is None:
        print(current)
    elif current != args.expect:
        print("Selected files changed. Recheck affected evidence.")
        return 1
    else:
        print("Selected files match. Verify runtime and test coverage separately.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
