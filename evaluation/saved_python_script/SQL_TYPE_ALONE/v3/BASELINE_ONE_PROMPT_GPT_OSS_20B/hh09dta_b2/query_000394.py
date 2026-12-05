import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    counts = (
        df_portad.groupby("ent")["folio"]
        .nunique()
        .reset_index(name="household_count")
    )
    max_count = counts["household_count"].max()
    result = counts[counts["household_count"] == max_count]
    return result