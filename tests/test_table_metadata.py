"""table_metadata.json must match the real data: one entry per table, and each
row_key identifies exactly one row.

Run from the repo root:
    python3 -m unittest discover -s tests
"""

import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE.table_metadata import (  # noqa: E402
    load_table_metadata,
)


DATA_DIR = ROOT / "raw_data" / "hh09dta_b2"


class TableMetadataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.metadata = load_table_metadata(DATA_DIR / "table_metadata.json")
        cls.tables = {path.stem: pd.read_stata(path) for path in sorted(DATA_DIR.glob("*.dta"))}

    def test_one_entry_per_table(self):
        self.assertEqual(set(self.metadata), set(self.tables))

    def test_row_key_identifies_one_row(self):
        for name, meta in self.metadata.items():
            with self.subTest(table=name):
                df = self.tables[name]
                self.assertTrue(set(meta.row_key) <= set(df.columns), meta.row_key)
                self.assertFalse(df[meta.row_key].isna().any().any(), "row_key has missing values")
                self.assertFalse(df.duplicated(meta.row_key).any(), "row_key is not unique")

    def test_household_tables_have_one_row_per_household(self):
        # A table whose row unit is "household" must be keyed by folio alone,
        # and a table keyed by more than folio must not claim to be households.
        for name, meta in self.metadata.items():
            with self.subTest(table=name):
                is_household = meta.row_unit.singular == "household"
                self.assertEqual(is_household, meta.row_key == ["folio"])


if __name__ == "__main__":
    unittest.main()
