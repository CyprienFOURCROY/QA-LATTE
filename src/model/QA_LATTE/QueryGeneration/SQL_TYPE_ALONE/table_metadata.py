# table_metadata.py
#
# What one row of each table is. The plan only says "count rows"; to phrase
# the question correctly ("how many households" vs "how many crime incidents")
# the question generator needs the row unit of every table.
#
# Source: raw_data/<dataset>/table_metadata.json. row_key lists the columns
# that identify one row and is checked against the data by
# tests/test_table_metadata.py.

import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


class RowUnit(BaseModel):
    model_config = ConfigDict(extra="forbid")

    singular: str = Field(min_length=1)
    plural: str = Field(min_length=1)


class TableMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")

    row_unit: RowUnit
    row_key: list[str] = Field(min_length=1)
    # What one row records, when it is more specific than the row unit: one
    # row of ii_portad is one household, and it records the household's
    # interviewed person. Used to say what a count of these rows counts.
    record_unit: RowUnit | None = None


class TableMetadataFile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tables: dict[str, TableMetadata]


def load_table_metadata(path: Path) -> dict[str, TableMetadata]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    data = {k: v for k, v in data.items() if not k.startswith("_")}

    return TableMetadataFile.model_validate(data).tables
