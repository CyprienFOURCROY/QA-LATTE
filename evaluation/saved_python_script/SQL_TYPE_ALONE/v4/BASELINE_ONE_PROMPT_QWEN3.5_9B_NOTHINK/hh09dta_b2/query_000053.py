import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter 1: "Whose diseased?" is "The respondent"
    # Column: se03ba_1. Value: 1
    mask_diseased = df_se["se03ba_1"] == 1

    # Filter 2: "Last 12 months number non-ag business owned/shared" >= 1
    # Column: nna02. Value >= 1
    mask_business = df_nna["nna02"] >= 1

    # Join tables on 'folio'
    # Start with portad to get 'ent' (State)
    df_joined = df_portad.merge(df_se, on="folio", how="inner")
    df_joined = df_joined.merge(df_nna, on="folio", how="inner")
    df_joined = df_joined.merge(df_ah, on="folio", how="inner")

    # Apply filters
    df_filtered = df_joined[mask_diseased & mask_business]

    # Calculate average "Value wash machine/stove" (ah04f_2) ignoring missing values
    # Group by 'ent' (State)
    agg_result = df_filtered.groupby("ent", as_index=False)["ah04f_2"].agg(["mean", "count"])
    agg_result.columns = ["ent", "avg_wash_machine", "num_households"]

    # Filter for average > 5000
    df_final = agg_result[agg_result["avg_wash_machine"] > 5000]

    # Sort by average descending and take top 5
    df_final = df_final.sort_values(by="avg_wash_machine", ascending=False).head(5)

    # Select and rename columns for output
    result = df_final[["ent", "avg_wash_machine", "num_households"]]
    result.columns = ["State", "average_value_wash_machine", "num_households"]

    return result