import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_inr = tables["ii_inr"]

    # Filter households where "Last 12 months HHM produce/sell canned goods" is "Yes"
    # Column: inr02b. Value 1 means Yes.
    mask_canned = df_inr["inr02b"] == 1.0

    # Filter households where "Value money paid in pesos last 12 months" > 0
    # Column: crh03_2.
    mask_paid = df_crh["crh03_2"] > 0.0

    # Combine masks
    mask_combined = mask_canned & mask_paid

    # Merge the relevant tables on 'folio'
    # We need 'ent' (State) from portad, 'crh03_2' from crh, and 'inr02b' from inr
    df_merged = df_portad.merge(df_crh, on="folio", how="inner")
    df_merged = df_merged.merge(df_inr, on="folio", how="inner")

    # Apply the combined filter
    df_filtered = df_merged[mask_combined]

    # Group by State ('ent') and calculate average of 'crh03_2' and count
    result = df_filtered.groupby("ent", as_index=False).agg(
        avg_paid=("crh03_2", "mean"),
        count_households=("crh03_2", "count")
    )

    # Filter out groups where average is not greater than 0 (though logically if count > 0 and values > 0, mean > 0)
    # However, if there are NaNs in crh03_2 that weren't filtered out by the initial mask (unlikely given mask_paid), we should be careful.
    # The mask_paid ensures we only selected rows where crh03_2 > 0. So mean will be > 0 if count > 0.
    # Just to be safe and follow instructions strictly:
    result = result[result["avg_paid"] > 0]

    # Sort by average paid descending
    result = result.sort_values("avg_paid", ascending=False)

    # Select only the required columns and rename for clarity if needed, but the prompt asks for specific metrics.
    # The prompt asks for: average "Value money paid..." and number of households.
    # Let's name the columns appropriately or just return the dataframe.
    # Usually, returning the dataframe with clear column names is best.
    # Columns: 'ent', 'avg_paid', 'count_households'
    
    # Reorder columns to match typical expectations: State, Average, Count
    result = result[["ent", "avg_paid", "count_households"]]

    return result