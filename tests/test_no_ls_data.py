"""v4 data: raw_data/hh09dta_b2/no_ls/ = the original tables and codebooks
without `ls`, and every v4 loader reads it (v2/v3 keep the original data).
Build the folder with src/pipeline/SQL_TYPE_ALONE/versions/v4/build_data.py."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evaluation"))

from src.pipeline import code_checking_utils as utils  # noqa: E402
from src.pipeline.data_paths import RAW_DATA_ROOT, dataset_dir  # noqa: E402

DATASET = "hh09dta_b2"
ORIGINAL = RAW_DATA_ROOT / DATASET
NO_LS = ORIGINAL / "no_ls"
TABLES_WITH_LS = {"ii_portad", "ii_ah", "ii_inr"}


class DatasetDirTest(unittest.TestCase):
    def test_versions_before_4_read_the_original_data(self):
        for version in (None, 2, 3, "3"):
            self.assertEqual(dataset_dir(DATASET, version), ORIGINAL)

    def test_v4_on_reads_the_folder_without_ls(self):
        for version in (4, "4", 5):
            self.assertEqual(dataset_dir(DATASET, version), NO_LS)

    def test_v4_generation_reads_the_folder_without_ls(self):
        from src.pipeline.SQL_TYPE_ALONE.versions.v4 import generation as v4
        self.assertEqual(v4.DATA_DIR, NO_LS)
        self.assertNotIn("ls", v4.load_tables(["ii_portad"])["ii_portad"].columns)
        self.assertNotIn("ls", v4.load_codebooks(["ii_portad"])["ii_portad"])


@unittest.skipUnless(NO_LS.exists(), "run versions/v4/build_data.py first")
class NoLsFolderTest(unittest.TestCase):
    def test_tables_are_the_originals_without_ls(self):
        for path in sorted(ORIGINAL.glob("*.dta")):
            with self.subTest(table=path.stem):
                original = pd.read_stata(path)
                new = pd.read_stata(NO_LS / path.name)
                self.assertNotIn("ls", new.columns)
                self.assertEqual("ls" in original.columns, path.stem in TABLES_WITH_LS)
                pd.testing.assert_frame_equal(new, original.drop(columns=["ls"], errors="ignore"), check_exact=True)

    def test_codebooks_are_the_originals_without_ls(self):
        for path in sorted((ORIGINAL / "codebook_json").iterdir()):
            with self.subTest(file=path.name):
                old = path.read_text(encoding="utf-8")
                new = (NO_LS / "codebook_json" / path.name).read_text(encoding="utf-8")
                if path.suffix == ".json":
                    expected = json.loads(old)
                    expected.pop("ls", None)
                    self.assertEqual(json.loads(new), expected)
                else:
                    self.assertNotIn('Column "ls"', new)
                    old_blocks = [b for b in old.strip().split("\n\n") if not b.startswith('Column "ls"')]
                    self.assertEqual(new.strip().split("\n\n"), old_blocks)

    def test_table_metadata_is_the_same_file(self):
        self.assertEqual((NO_LS / "table_metadata.json").read_bytes(),
                         (ORIGINAL / "table_metadata.json").read_bytes())


@unittest.skipUnless(NO_LS.exists(), "run versions/v4/build_data.py first")
class LoadersFollowTheVersionTest(unittest.TestCase):
    row = pd.Series({
        "source_dataset": DATASET,
        "tables": json.dumps(["ii_portad", "ii_ah", "ii_inr", "ii_crh"]),
        "text": json.dumps(["ii_portad_enriched.txt", "ii_ah_enriched.txt", "ii_inr_enriched.txt",
                            "ii_crh_enriched.txt"]),
    })

    def test_check_and_gold_loader(self):
        for table, df in utils.load_tables_for_row(self.row, 4).items():
            self.assertNotIn("ls", df.columns, table)
        self.assertIn("ls", utils.load_tables_for_row(self.row, 3)["ii_portad"].columns)
        self.assertIn("ls", utils.load_tables_for_row(self.row)["ii_portad"].columns)
        catalog = utils.load_catalog_for_row(self.row, utils.load_tables_for_row(self.row, 4), 4)
        self.assertNotIn("ls", catalog.codebooks["ii_ah"])

    def test_agent_schema_text(self):
        import semeval_harness as harness
        names, texts = json.loads(self.row["tables"]), json.loads(self.row["text"])
        v4 = harness.build_schema_text(DATASET, names, texts, 4)
        v3 = harness.build_schema_text(DATASET, names, texts, 3)
        self.assertNotIn("'ls'", v4)
        self.assertNotIn('Column "ls"', v4)
        self.assertIn("'ls'", v3)
        self.assertIn('Column "ls"', v3)
        self.assertNotIn("ls", harness.load_tables(DATASET, ["ii_ah"], 4)["ii_ah"].columns)

    def test_openhands_workspace(self):
        import generate_and_execute_spider_agent as spider
        with tempfile.TemporaryDirectory() as tmp:
            for version, has_ls in ((4, False), (3, True)):
                ws = Path(tmp) / f"v{version}"
                spider.build_workspace(self.row, "pandas", ws, version)
                self.assertEqual("ls" in pd.read_stata(ws / "ii_portad.dta").columns, has_ls)
                # ii_crh is a symlink in no_ls/: the container needs a real file.
                self.assertFalse((ws / "ii_crh.dta").is_symlink())
                pd.testing.assert_frame_equal(pd.read_stata(ws / "ii_crh.dta"),
                                              pd.read_stata(ORIGINAL / "ii_crh.dta"))
                self.assertEqual('Column "ls"' in (ws / "codebook.md").read_text(encoding="utf-8"), has_ls)


if __name__ == "__main__":
    unittest.main()
