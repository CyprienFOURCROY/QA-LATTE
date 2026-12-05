import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households that own a motor vehicle and own/share a non-ag business
    filtered_df = (
        df_ah
        .merge(df_nna, on=["folio", "ls"])
        .query("ah03d == 1 & nna01 == 1")
    )

    # Merge with portad to get state information
    result_df = (
        filtered_df
        .merge(df_portad[["folio", "ls", "ent"]], on=["folio", "ls"])
        .groupby("ent")
        .agg(
            {
                "nna02": lambda x: np.nanmean(x),
                "folio": "count"
            }
        )
        .reset_index()
        .rename(columns={"folio": "household_count"})
    )

    return result_df