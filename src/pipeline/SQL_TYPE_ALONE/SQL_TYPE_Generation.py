"""Generate benchmark queries for one version.

Each version has its own prompt and generation code in
src/pipeline/SQL_TYPE_ALONE/versions/v<N>/ (prompt.py, generation.py,
README.md); this script only picks the version:

    python3 src/pipeline/SQL_TYPE_ALONE/SQL_TYPE_Generation.py --version 4 --n-queries 5
    python3 src/pipeline/SQL_TYPE_ALONE/SQL_TYPE_Generation.py --version 4 --help

The other options belong to the version's own command line (its cli()).
See versions/README.md for what each version is.
"""

import argparse
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

VERSIONS_DIR = Path(__file__).resolve().parent / "versions"


def available_versions() -> list[int]:
    return sorted(int(p.name[1:]) for p in VERSIONS_DIR.glob("v[0-9]*") if (p / "generation.py").exists())


def version_module(version: int):
    if version not in available_versions():
        raise SystemExit(f"No generation code for v{version} (available: {available_versions()}).")
    return importlib.import_module(f"src.pipeline.SQL_TYPE_ALONE.versions.v{version}.generation")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--version", type=int, required=True, help=f"one of {available_versions()}")
    args, rest = parser.parse_known_args(argv)
    version_module(args.version).cli(rest)


if __name__ == "__main__":
    main()
