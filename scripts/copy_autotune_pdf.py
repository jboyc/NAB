#!/usr/bin/env python3
"""Copy AutoTune PESI PDF files located a fixed depth below a root folder.

This utility searches a directory tree for PDF files whose names start with
``AutoTune_PESI_`` and copies the matches to a destination folder.  By default
only files exactly ``depth`` levels below the root (excluding the file itself)
are copied.  The default depth is five to match the layout used in production
archives, but it can be adjusted via the ``--depth`` argument.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Copy AutoTune PESI PDF files located a fixed depth below a root "
            "directory."
        )
    )
    parser.add_argument(
        "root",
        type=Path,
        help="Path to the top-level directory that contains the archive data.",
    )
    parser.add_argument(
        "destination",
        type=Path,
        nargs="?",
        default=Path(r"C:\Users\benjamc\Desktop\ASBRU"),
        help=(
            "Directory where matching PDFs will be copied. Defaults to "
            "'C:\\Users\\benjamc\\Desktop\\ASBRU'."
        ),
    )
    parser.add_argument(
        "--depth",
        type=int,
        default=5,
        help=(
            "Required folder depth (relative to the root) of the PDF. The "
            "default of 5 matches the provided archive example."
        ),
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List the files that would be copied without copying them.",
    )
    return parser.parse_args()


def find_autotune_pdfs(root: Path, depth: int) -> list[Path]:
    """Return matching PDF files exactly ``depth`` directories below ``root``."""
    matches: list[Path] = []
    pattern = "AutoTune_PESI_*.pdf"
    for pdf in root.rglob(pattern):
        if not pdf.is_file():
            continue
        try:
            relative_parts = pdf.relative_to(root).parts
        except ValueError:
            # The file is not under root; skip it.
            continue
        folder_depth = len(relative_parts) - 1
        if folder_depth == depth:
            matches.append(pdf)
    return matches


def ensure_destination(destination: Path) -> None:
    if destination.exists() and not destination.is_dir():
        raise ValueError(f"Destination '{destination}' exists and is not a directory")
    destination.mkdir(parents=True, exist_ok=True)


def copy_pdfs(pdfs: list[Path], destination: Path, dry_run: bool = False) -> None:
    if not pdfs:
        print("No matching AutoTune PESI PDF files were found.")
        return

    ensure_destination(destination)

    for pdf in pdfs:
        target = destination / pdf.name
        if dry_run:
            print(f"[DRY RUN] Would copy '{pdf}' -> '{target}'")
        else:
            shutil.copy2(pdf, target)
            print(f"Copied '{pdf}' -> '{target}'")


def main() -> None:
    args = parse_args()
    root = args.root.expanduser().resolve()
    destination = args.destination.expanduser().resolve()

    if not root.is_dir():
        raise SystemExit(f"Root path '{root}' is not a directory.")

    pdfs = find_autotune_pdfs(root, args.depth)
    copy_pdfs(pdfs, destination, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
