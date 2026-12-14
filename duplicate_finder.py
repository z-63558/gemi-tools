"""Find duplicate files by content. Read-only: this tool never deletes.

How it works (the plain-language version):
1. Group files by size first -- different size means different content,
   so most files never need to be read at all.
2. Only for same-size files, compute a SHA-256 fingerprint, reading the
   file in small chunks so big files do not fill up memory.
3. Files with the same fingerprint are duplicates.

Usage:
    python3 duplicate_finder.py <folder> [--min-size BYTES] [--json]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

CHUNK_SIZE = 64 * 1024


def file_fingerprint(path: Path) -> str:
    """SHA-256 of a file, read in chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_duplicates(root: Path, min_size: int = 1) -> list[dict]:
    """Return groups of files under *root* with identical content.

    Each group is {"sha256": ..., "size": ..., "paths": [...]} with paths
    sorted. Symlinks are skipped so a link and its target are not reported
    as duplicates. Unreadable files are skipped, not fatal.
    """
    by_size: dict[int, list[Path]] = defaultdict(list)
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue
        try:
            size = path.stat().st_size
        except OSError:
            continue
        if size >= min_size:
            by_size[size].append(path)

    groups: list[dict] = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_hash: dict[str, list[Path]] = defaultdict(list)
        for path in paths:
            try:
                by_hash[file_fingerprint(path)].append(path)
            except OSError:
                continue
        for fingerprint, same in by_hash.items():
            if len(same) > 1:
                groups.append(
                    {
                        "sha256": fingerprint,
                        "size": size,
                        "paths": [str(p) for p in sorted(same)],
                    }
                )
    # Biggest waste first: size x extra copies.
    groups.sort(key=lambda g: g["size"] * (len(g["paths"]) - 1), reverse=True)
    return groups


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Find duplicate files (read-only).")
    parser.add_argument("folder", type=Path, help="folder to scan")
    parser.add_argument(
        "--min-size", type=int, default=1, help="ignore files smaller than this (bytes)"
    )
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = parser.parse_args(argv)

    if not args.folder.is_dir():
        print(f"not a folder: {args.folder}", file=sys.stderr)
        return 2

    groups = find_duplicates(args.folder, min_size=args.min_size)
    if args.json:
        print(json.dumps(groups, ensure_ascii=False, indent=2))
    elif not groups:
        print("No duplicate files found.")
    else:
        for group in groups:
            print(f"{group['size']} bytes x {len(group['paths'])} copies:")
            for path in group["paths"]:
                print(f"  {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
