"""Inject a reproducible 1-in-1000 missing-value sample into complete raw CSVs."""
from __future__ import annotations

import argparse
import math
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

RATE = 1 / 1000
RANDOM_SEED = 42
BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
BACKUP_DIR = BASE_DIR / "data" / "raw_original"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--restore",
        action="store_true",
        help="restore complete raw CSVs from their pristine backups without injecting",
    )
    args = parser.parse_args()

    raw_files = sorted(RAW_DIR.glob("*_complete_raw.csv"))
    if not raw_files:
        raise SystemExit(f"No *_complete_raw.csv files found in {RAW_DIR}")

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    backups = {path: BACKUP_DIR / path.name for path in raw_files}

    if args.restore:
        missing = [backup.name for backup in backups.values() if not backup.exists()]
        if missing:
            raise SystemExit("Cannot restore; pristine backups are missing: " + ", ".join(missing))
        for raw_path, backup_path in backups.items():
            shutil.copy2(backup_path, raw_path)
        print(f"Restored {len(raw_files)} complete raw files from {BACKUP_DIR}.")
        return

    # Save each pristine input once. On later runs, always start from this baseline,
    # so repeated execution does not accumulate extra missing values.
    for raw_path, backup_path in backups.items():
        if not backup_path.exists():
            shutil.copy2(raw_path, backup_path)

    frames = []
    candidate_parts = []
    offset = 0
    for raw_path, backup_path in backups.items():
        frame = pd.read_csv(backup_path, index_col="date", parse_dates=True)
        numeric_columns = [
            column for column in frame.columns
            if pd.api.types.is_numeric_dtype(frame[column])
        ]
        if not numeric_columns:
            raise SystemExit(f"No numeric data columns found in {backup_path.name}")

        values = frame[numeric_columns].to_numpy(dtype=float)
        valid_positions = np.flatnonzero(np.isfinite(values) & (values != -999))
        candidate_parts.append(offset + valid_positions)
        frames.append((raw_path, frame, numeric_columns, offset, values.shape))
        offset += values.size

    candidates = np.concatenate(candidate_parts) if candidate_parts else np.array([], dtype=np.int64)
    if candidates.size == 0:
        raise SystemExit("No valid numeric values available for injection")

    injection_count = max(1, int(math.floor(candidates.size * RATE + 0.5)))
    rng = np.random.default_rng(RANDOM_SEED)
    selected = np.sort(rng.choice(candidates, size=injection_count, replace=False))

    total_injected = 0
    for raw_path, frame, numeric_columns, file_offset, shape in frames:
        row_count, column_count = shape
        file_end = file_offset + row_count * column_count
        local_positions = selected[(selected >= file_offset) & (selected < file_end)] - file_offset
        data_column_positions = frame.columns.get_indexer(numeric_columns)
        for flat_position in local_positions:
            row_position, numeric_column_position = divmod(int(flat_position), column_count)
            frame.iat[int(row_position), int(data_column_positions[numeric_column_position])] = -999
        frame.to_csv(raw_path)
        total_injected += len(local_positions)
        print(f"{raw_path.name}: injected {len(local_positions)} values")

    print(
        f"Injected {total_injected} values across {len(raw_files)} files "
        f"({total_injected / candidates.size:.4%} of {candidates.size} eligible values)."
    )
    print("Run the notebook from Section C onward to refresh data/clean.")
    print("Run `python inject_missing_values.py --restore` to restore pristine raw files.")


if __name__ == "__main__":
    main()
