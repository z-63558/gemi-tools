"""Safe file organizer: plan first, move only when told to.

Lesson notes (automation basics):
- Separate *planning* from *doing*: ``plan_moves`` only reads the folder,
  ``apply_plan`` is the only function that touches files. That makes the
  tool easy to test and safe to run as a dry-run preview.
- Never overwrite: if the destination name is taken (on disk or already
  planned), pick ``name (1).ext``, ``name (2).ext`` ... instead.
- Skip hidden files (names starting with ".") and sub-directories, so a
  run never rearranges things it does not understand.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from datetime import datetime
from pathlib import Path

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".xls", ".xlsx", ".ppt", ".pptx"},
    "Audio": {".mp3", ".wav", ".flac", ".m4a"},
    "Video": {".mp4", ".mov", ".mkv", ".avi"},
    "Archives": {".zip", ".tar", ".gz", ".rar", ".7z"},
    "Code": {".py", ".js", ".html", ".css", ".json", ".sh"},
}
_EXT_TO_CATEGORY = {ext: name for name, exts in CATEGORIES.items() for ext in exts}


def category_for(path: Path) -> str:
    """Folder name for a file, based on its extension (case-insensitive)."""
    ext = path.suffix.lower()
    if not ext:
        return "NoExtension"
    return _EXT_TO_CATEGORY.get(ext, "Other")


def _free_destination(folder: Path, filename: str, planned: set[Path]) -> Path:
    """First destination in ``folder`` that is neither on disk nor planned."""
    candidate = folder / filename
    stem, suffix = Path(filename).stem, Path(filename).suffix
    counter = 1
    while candidate.exists() or candidate in planned:
        candidate = folder / f"{stem} ({counter}){suffix}"
        counter += 1
    return candidate


def plan_moves(folder: Path, by: str = "extension") -> list[dict]:
    """Return the moves that *would* happen, without changing anything.

    ``by="extension"`` groups into Images/Documents/... sub-folders;
    ``by="month"`` groups into ``YYYY-MM`` sub-folders by modified time.
    Files already inside a sub-folder are left alone (only the top level
    of ``folder`` is scanned), so re-running is a no-op.
    """
    if by not in ("extension", "month"):
        raise ValueError(f"by must be 'extension' or 'month', got {by!r}")
    if not folder.is_dir():
        raise NotADirectoryError(f"not a folder: {folder}")

    plan: list[dict] = []
    planned_destinations: set[Path] = set()
    for entry in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
        if not entry.is_file() or entry.name.startswith("."):
            continue
        if by == "extension":
            group = category_for(entry)
        else:
            group = datetime.fromtimestamp(entry.stat().st_mtime).strftime("%Y-%m")
        destination = _free_destination(folder / group, entry.name, planned_destinations)
        planned_destinations.add(destination)
        plan.append({"source": entry, "destination": destination, "group": group})
    return plan


def apply_plan(plan: list[dict]) -> dict:
    """Execute a plan from :func:`plan_moves`. Never overwrites a file."""
    moved, skipped = [], []
    for move in plan:
        source, destination = move["source"], move["destination"]
        if not source.is_file() or destination.exists():
            skipped.append(move)
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(source), str(destination))
        moved.append(move)
    return {"moved": moved, "skipped": skipped}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Organize a folder's files into sub-folders.")
    parser.add_argument("folder", type=Path, help="folder to organize (top level only)")
    parser.add_argument("--by", choices=["extension", "month"], default="extension")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="actually move files (default is a dry-run preview that changes nothing)",
    )
    args = parser.parse_args(argv)

    try:
        plan = plan_moves(args.folder, by=args.by)
    except (NotADirectoryError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    if not plan:
        print("Nothing to organize.")
        return 0
    for move in plan:
        print(f"{move['source'].name}  ->  {move['group']}/{move['destination'].name}")
    if not args.apply:
        print(f"\nDry run: {len(plan)} file(s) would move. Re-run with --apply to do it.")
        return 0
    result = apply_plan(plan)
    print(f"\nMoved {len(result['moved'])} file(s), skipped {len(result['skipped'])}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
