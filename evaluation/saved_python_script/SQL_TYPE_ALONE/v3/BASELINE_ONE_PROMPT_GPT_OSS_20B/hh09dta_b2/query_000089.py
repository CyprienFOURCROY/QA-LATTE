import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    # Filter households with Result Interview == 20
    df_filtered = df_portad[df_portad["rel"] == 20]
    # Compute average age per state
    result = (
        df_filtered.groupby("ent")["edad"]
        .mean()
        .reset_index()
        .rename(columns={"edad": "average_age"})
        .sort_values("average_age", ascending=False)
        .reset_index(drop=True)
    )
    return result