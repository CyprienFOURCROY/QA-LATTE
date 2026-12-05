import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    # Merge on household and individual identifiers
    df = pd.merge(df_ah, df_portad, on=["folio", "ls"], how="inner")
    # Filter households where HHM owns living house (ah03a == 1)
    df_filtered = df[df["ah03a"] == 1]
    # Replace missing values in value living house with 0
    df_filtered = df_filtered.copy()
    df_filtered["ah04a_2"] = df_filtered["ah04a_2"].fillna(0)
    # Compute average per state
    avg_by_state = (
        df_filtered.groupby("ent")["ah04a_2"]
        .mean()
        .reset_index()
        .rename(columns={"ah04a_2": "average_value_living_house"})
        .sort_values("average_value_living_house", ascending=False)
        .head(5)
    )
    return avg_by_state