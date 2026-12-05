"""Where each benchmark version reads its tables and codebooks.

v2 and v3 read raw_data/<dataset>/ as delivered. From v4 on, the tables come
without the `ls` column: raw_data/<dataset>/no_ls/, built by
src/pipeline/SQL_TYPE_ALONE/versions/v4/build_data.py.

Why: `ls` (Individual ID of the respondent) is in ii_portad (text '02'),
ii_ah and ii_inr (float32 2.0). Each of these tables has one row per
household with the same `ls` value, so `folio` alone joins them. Agents still
merged on ["folio", "ls"], which crashes: text vs float, or `ls` missing from
the other table. No v4 plan uses `ls`.

Only pathlib here: the evaluation scripts and the viewer import this module.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_ROOT = ROOT / "raw_data"

NO_LS_FROM_VERSION = 4
NO_LS_FOLDER = "no_ls"
DROPPED_COLUMN = "ls"


def dataset_dir(source_dataset: str, version: int | str | None = None) -> Path:
    """The folder holding <table>.dta, codebook_json/ and table_metadata.json.

    version=None means the original data (callers that predate versions)."""
    base = RAW_DATA_ROOT / source_dataset
    if version is not None and int(version) >= NO_LS_FROM_VERSION:
        return base / NO_LS_FOLDER
    return base
