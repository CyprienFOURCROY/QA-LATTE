import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    # Merge on household and individual identifiers
    df = pd.merge(df_ah, df_portad, on=["folio", "ls"], how="inner")
    # Filter households where motor vehicle is owned
    df_motor = df[df["ah03d"] == 1]
    # Compute average value of living house per state, ignoring NaNs
    avg_by_state = (
        df_motor.groupby("ent")["ah04a_2"]
        .mean()
        .reset_index()
        .rename(columns={"ah04a_2": "average_value_living_house"})
    )
    # Get top 5 states by average
    result = avg_by_state.sort_values(
        by="average_value_living_house", ascending=False
    ).head(5).reset_index(drop=True)
    return result