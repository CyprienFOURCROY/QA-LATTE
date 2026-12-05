import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households where HHM does not own a motor vehicle and received more than 0 from Other Government Program
    filtered_df = (
        df_ah[df_ah["ah03d"] == 3]
        .merge(df_in[df_in["in02a10"] > 0], on=["folio", "ls"])
        .merge(df_portad, on=["folio", "ls"])
    )

    # Group by state and calculate average age and count of households
    result = (
        filtered_df.groupby("ent")
        .agg({"edad": "mean", "folio": "count"})
        .reset_index()
        .rename(columns={"edad": "average_age", "folio": "household_count"})
    )

    # Find the minimum number of households across states
    min_households = result["household_count"].min()

    # Filter states with at least the minimum number of households
    result = result[result["household_count"] >= min_households]

    # Sort by average age in descending order and select top 5
    result = result.sort_values(by="average_age", ascending=False).head(5)

    return result