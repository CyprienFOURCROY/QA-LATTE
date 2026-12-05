"""Build v4's data: raw_data/<dataset>/no_ls/, the tables without `ls`.

    python3 src/pipeline/SQL_TYPE_ALONE/versions/v4/build_data.py [--dataset hh09dta_b2] [--force]

For every table with an `ls` column (ii_portad, ii_ah, ii_inr) the .dta file is
written again without it (Stata format 114, latin-1, as the originals; same
variable labels and data label; the files carry no value labels), and the
`ls` entry is removed from its codebook files (codebook_json/<table>*.json and
<table>_enriched.txt). Every other file is a relative symlink to the original.
After writing, each rewritten table is read back and compared with the
original minus `ls` (values and dtypes, with and without categorical
conversion), and each codebook with the original minus its `ls` entry; any
difference raises. Why `ls` is dropped: src/pipeline/data_paths.py.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))

import argparse
import json
import os
import shutil

import pandas as pd

from src.pipeline.data_paths import DROPPED_COLUMN, NO_LS_FOLDER, RAW_DATA_ROOT

BLOCK_SEPARATOR = "\n\n"


def read_dta(path: Path, convert_categoricals: bool = True) -> pd.DataFrame:
    return pd.read_stata(path, convert_categoricals=convert_categoricals)


def write_table_without(src: Path, dst: Path, column: str) -> None:
    with pd.io.stata.StataReader(src) as reader:
        df = reader.read(convert_categoricals=False)
        variable_labels = reader.variable_labels()
        data_label = reader.data_label
        if reader.value_labels():
            raise ValueError(f"{src} has value labels: this script does not copy them")
    df = df.drop(columns=[column])
    labels = {c: variable_labels[c] for c in df.columns if variable_labels.get(c)}
    df.to_stata(dst, write_index=False, version=114, variable_labels=labels, data_label=data_label)

    for convert in (True, False):
        expected = read_dta(src, convert).drop(columns=[column])
        pd.testing.assert_frame_equal(read_dta(dst, convert), expected, check_exact=True)


def json_without(path: Path, key: str) -> str:
    """The file's JSON without `key`, written in the file's own layout."""
    text = path.read_text(encoding="utf-8")
    data = json.loads(text)
    for ensure_ascii in (False, True):
        if json.dumps(data, indent=4, ensure_ascii=ensure_ascii) == text:
            data.pop(key, None)
            return json.dumps(data, indent=4, ensure_ascii=ensure_ascii)
    raise ValueError(f"{path}: unknown JSON layout, cannot rewrite it unchanged")


def text_without(path: Path, column: str) -> str:
    """The codebook text without the 'Column "<column>" means: ...' block."""
    text = path.read_text(encoding="utf-8")
    blocks = text.rstrip("\n").split(BLOCK_SEPARATOR)
    kept = [b for b in blocks if not b.startswith(f'Column "{column}" means:')]
    return BLOCK_SEPARATOR.join(kept) + text[len(text.rstrip("\n")):]


def link(src: Path, dst: Path) -> None:
    dst.symlink_to(os.path.relpath(src, dst.parent))


def build(dataset: str, force: bool = False) -> Path:
    src_dir = RAW_DATA_ROOT / dataset
    out = src_dir / NO_LS_FOLDER
    if out.exists():
        if not force:
            raise SystemExit(f"{out} exists (use --force to rebuild it)")
        shutil.rmtree(out)
    (out / "codebook_json").mkdir(parents=True)

    with_ls = []
    for path in sorted(src_dir.glob("*.dta")):
        with pd.io.stata.StataReader(path) as reader:
            columns = reader.read(nrows=1).columns
        if DROPPED_COLUMN in columns:
            with_ls.append(path.stem)
            write_table_without(path, out / path.name, DROPPED_COLUMN)
        else:
            link(path, out / path.name)

    for path in sorted(src_dir.iterdir()):
        if path.is_file() and path.suffix != ".dta":
            link(path, out / path.name)

    for path in sorted((src_dir / "codebook_json").iterdir()):
        table = path.name.split("_enriched")[0].removesuffix(".json")
        dst = out / "codebook_json" / path.name
        if table not in with_ls:
            link(path, dst)
        elif path.suffix == ".json":
            dst.write_text(json_without(path, DROPPED_COLUMN), encoding="utf-8")
            expected = json.loads(path.read_text(encoding="utf-8"))
            expected.pop(DROPPED_COLUMN, None)
            assert json.loads(dst.read_text(encoding="utf-8")) == expected
        else:
            dst.write_text(text_without(path, DROPPED_COLUMN), encoding="utf-8")
            assert f'Column "{DROPPED_COLUMN}"' not in dst.read_text(encoding="utf-8")

    print(f"Built {out}: `{DROPPED_COLUMN}` removed from {', '.join(with_ls)}; other files linked.")
    return out


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dataset", default="hh09dta_b2")
    parser.add_argument("--force", action="store_true", help="rebuild if the folder exists")
    args = parser.parse_args(argv)
    build(args.dataset, args.force)


if __name__ == "__main__":
    main()
