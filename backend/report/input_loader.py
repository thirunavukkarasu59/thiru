"""
Input loader utilities for heart rate report scripts.

Supports BPM extraction from common file formats:
- Plain text-like files: .txt, .log, .dat, .md, .rtf
- Delimited files: .csv, .tsv
- JSON files: .json
- Excel files: .xlsx, .xls
- Unknown extensions: best-effort text extraction fallback
"""

from __future__ import annotations

import csv
import json
import os
import re
from typing import Any, Iterable, List


MIN_BPM = 30
MAX_BPM = 240


def load_bpm_data_from_file(file_path: str) -> List[int]:
    """Load BPM values from a file and validate values.

    Args:
        file_path: Path to an input file containing BPM data.

    Returns:
        List of validated BPM integer values.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Input file not found: {file_path}")

    extension = os.path.splitext(file_path)[1].lower()

    if extension in {".csv", ".tsv"}:
        values = _parse_delimited_file(file_path, delimiter="\t" if extension == ".tsv" else ",")
    elif extension == ".json":
        values = _parse_json_file(file_path)
    elif extension in {".xlsx", ".xls"}:
        values = _parse_excel_file(file_path)
    else:
        values = _parse_text_like_file(file_path)

    bpm_values = _validate_bpm_values(values)
    if len(bpm_values) < 2:
        raise ValueError("At least 2 BPM values are required to generate a report")

    return bpm_values


def _parse_text_like_file(file_path: str) -> List[int]:
    with open(file_path, "rb") as file:
        raw_bytes = file.read()

    if not raw_bytes:
        raise ValueError("Input file is empty")

    text = raw_bytes.decode("utf-8", errors="ignore")
    if not text.strip():
        raise ValueError("Input file does not contain readable text data")

    return _extract_ints_from_text(text)


def _parse_delimited_file(file_path: str, delimiter: str) -> List[int]:
    values: List[int] = []
    with open(file_path, "r", encoding="utf-8", newline="") as file:
        sample = file.read(2048)
        file.seek(0)

        if not sample.strip():
            raise ValueError("Input file is empty")

        sniffer = csv.Sniffer()
        has_header = False
        try:
            has_header = sniffer.has_header(sample)
        except csv.Error:
            has_header = False

        if has_header:
            reader = csv.DictReader(file, delimiter=delimiter)
            bpm_columns = [name for name in (reader.fieldnames or []) if name and "bpm" in name.lower()]

            for row in reader:
                if bpm_columns:
                    for column in bpm_columns:
                        values.extend(_extract_ints_from_text(str(row.get(column, ""))))
                else:
                    for cell in row.values():
                        values.extend(_extract_ints_from_text(str(cell)))
        else:
            reader = csv.reader(file, delimiter=delimiter)
            for row in reader:
                for cell in row:
                    values.extend(_extract_ints_from_text(str(cell)))

    return values


def _parse_json_file(file_path: str) -> List[int]:
    with open(file_path, "r", encoding="utf-8") as file:
        try:
            data = json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON file: {exc}") from exc

    values: List[int] = []
    _collect_json_numbers(data, values)
    return values


def _collect_json_numbers(item: Any, values: List[int]) -> None:
    if isinstance(item, dict):
        for key, value in item.items():
            if isinstance(value, (int, float)) and "bpm" in str(key).lower():
                values.append(int(value))
            else:
                _collect_json_numbers(value, values)
        return

    if isinstance(item, list):
        if all(isinstance(value, (int, float)) for value in item):
            values.extend(int(value) for value in item)
        else:
            for value in item:
                _collect_json_numbers(value, values)
        return

    if isinstance(item, (int, float)):
        values.append(int(item))
        return

    if isinstance(item, str):
        values.extend(_extract_ints_from_text(item))


def _parse_excel_file(file_path: str) -> List[int]:
    try:
        import pandas as pd
    except Exception as exc:
        raise ValueError(
            "Excel input requires pandas/openpyxl. Install dependencies and retry."
        ) from exc

    try:
        sheets = pd.read_excel(file_path, sheet_name=None)
    except Exception as exc:
        raise ValueError(f"Could not read Excel file: {exc}") from exc

    values: List[int] = []
    for frame in sheets.values():
        bpm_columns = [column for column in frame.columns if "bpm" in str(column).lower()]

        if bpm_columns:
            for column in bpm_columns:
                series = frame[column].dropna()
                values.extend(_extract_from_iterable(series.tolist()))
        else:
            values.extend(_extract_from_iterable(frame.fillna("").values.flatten().tolist()))

    return values


def _extract_from_iterable(items: Iterable[Any]) -> List[int]:
    values: List[int] = []
    for item in items:
        if isinstance(item, (int, float)):
            values.append(int(item))
        else:
            values.extend(_extract_ints_from_text(str(item)))
    return values


def _extract_ints_from_text(text: str) -> List[int]:
    return [int(match) for match in re.findall(r"\d+", text)]


def _validate_bpm_values(values: List[int]) -> List[int]:
    bpm_values = [value for value in values if MIN_BPM <= int(value) <= MAX_BPM]

    if not bpm_values:
        raise ValueError(
            "No valid BPM values found. Expected numeric BPM values in the range 30-240."
        )

    return bpm_values
