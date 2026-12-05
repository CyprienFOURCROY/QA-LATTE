import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes" (1)
    # inr02a: 1 = Yes, 3 = No
    mask_dairy = df_inr["inr02a"] == 1.0

    # Filter households where "Last 12 months money owed credit/loans" is "Value" (1)
    # crh02_1: 1 = Value, 2 = Did not incur debts, 8 = DK
    mask_credit = df_crh["crh02_1"] == 1.0

    # Merge tables on 'folio'
    df_merged = df_portad.merge(df_inr, on="folio", how="inner")
    df_merged = df_merged.merge(df_crh, on="folio", how="inner")

    # Apply filters
    df_filtered = df_merged[mask_dairy & mask_credit]

    # Group by 'ent' (State) and calculate count and average age
    result = df_filtered.groupby("ent", as_index=False).agg(
        count=("folio", "size"),
        avg_age=("edad", "mean")
    )

    # Sort by count descending and take top 5
    result = result.sort_values("count", ascending=False).head(5)

    # Rename columns to match expected output format if necessary, 
    # but the question asks for "Which 5 values... have the highest number... For each, also give that number, and the average..."
    # So columns should be: ent, count, avg_age
    result.columns = ["State", "count", "avg_age"]

    return result