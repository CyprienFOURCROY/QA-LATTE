import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Filter households where HHM owns motor vehicle (value 1.0)
    df_ah_filtered = df_ah[df_ah["ah03d"] == 1.0]

    # Merge with portad to get age and state
    df_merged = pd.merge(df_ah_filtered, df_portad, on="folio", how="inner")

    # Group by State and calculate average age and count of households
    result = df_merged.groupby("ent").agg(
        average_age=("edad", "mean"),
        n_households=("folio", "nunique")
    ).reset_index()

    # Sort by average age descending and get top 5
    result = result.sort_values(by="average_age", ascending=False).head(5)

    return result