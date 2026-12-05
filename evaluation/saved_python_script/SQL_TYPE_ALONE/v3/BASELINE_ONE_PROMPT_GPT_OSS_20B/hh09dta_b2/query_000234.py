import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    # Filter households where HHM owns living house (ah03a == 1)
    df_ah_filtered = df_ah[df_ah["ah03a"] == 1]
    # Merge with portad to get state (ent)
    df_merged = df_ah_filtered.merge(df_portad[["folio", "ls", "ent"]], on=["folio", "ls"], how="inner")
    # Treat missing Value living house as 0
    df_merged["ah04a_2_filled"] = df_merged["ah04a_2"].fillna(0)
    # Compute average per state
    result = (
        df_merged.groupby("ent")["ah04a_2_filled"]
        .mean()
        .reset_index()
        .rename(columns={"ah04a_2_filled": "average_value_living_house"})
        .sort_values("average_value_living_house", ascending=False)
        .head(5)
    )
    return result