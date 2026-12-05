import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    filtered = df_portad[df_portad["rel"] == 20]
    counts = (
        filtered.groupby("ent")["folio"]
        .nunique()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
        .head(5)
    )
    return counts