#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import re
from datetime import date, datetime
from pathlib import Path

from numbers_parser import Document


DEFAULT_SOURCE = Path("アラカク選手名鑑.numbers")
DEFAULT_OUTPUT_DIR = Path("csv")


def safe_filename(name: str) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|]+', "_", name).strip()
    return cleaned or "table"


def cell_value_for_csv(cell: object) -> str:
    if cell is None:
        return ""

    value = getattr(cell, "value", None)
    if value is None:
        return ""

    if isinstance(value, datetime):
        if value.time() == datetime.min.time():
            return value.date().isoformat()
        return value.isoformat(sep=" ")

    if isinstance(value, date):
        return value.isoformat()

    if isinstance(value, float):
        if value.is_integer():
            return str(int(value))
        return format(value, ".15g")

    return str(value)


def export_numbers_to_csv(source: Path, output_dir: Path) -> list[Path]:
    doc = Document(source)
    output_dir.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    for sheet in doc.sheets:
        for table in sheet.tables:
            filename = safe_filename(sheet.name)
            if len(sheet.tables) > 1:
                filename += "_" + safe_filename(table.name)

            output_path = output_dir / f"{filename}.csv"
            with output_path.open("w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                for row in table.rows():
                    writer.writerow([cell_value_for_csv(cell) for cell in row])

            written.append(output_path)

    return written


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export every table in an Apple Numbers document to CSV files."
    )
    parser.add_argument(
        "source",
        nargs="?",
        type=Path,
        default=DEFAULT_SOURCE,
        help=f"Numbers file to read. Default: {DEFAULT_SOURCE}",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help=f"Directory for generated CSV files. Default: {DEFAULT_OUTPUT_DIR}",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    written = export_numbers_to_csv(args.source, args.output_dir)

    for path in written:
        print(path)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
