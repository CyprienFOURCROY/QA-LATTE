import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]

    # Filter households based on conditions
    filtered_df = (
        df_portad
        .merge(df_se, on="folio")
        .merge(df_nna, on="folio")
        .query("ls == '01' & se01d == 1 & nna01 == 1")
    )

    # Group by state and calculate required statistics
    result = (
        filtered_df
        .groupby("ent")
        .agg({"folio": "count", "edad": "mean"})
        .reset_index()
        .rename(columns={"folio": "household_count", "edad": "average_age"})
        .sort_values(by="household_count", ascending=False)
        .head(5)
    )

    return result