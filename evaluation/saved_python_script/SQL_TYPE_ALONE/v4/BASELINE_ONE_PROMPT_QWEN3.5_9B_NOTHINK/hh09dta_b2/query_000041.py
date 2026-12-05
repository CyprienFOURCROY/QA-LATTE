import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]

    # Filter households where "District buildings abandoned?" (vlh01a) is "Yes" (1)
    # vlh01a values: 1: Yes, 3: No, 8: DK
    mask_abandoned = df_vlh["vlh01a"] == 1.0
    df_filtered = df_vlh[mask_abandoned]

    # Merge with portad to get State (ent)
    df_merged = df_filtered.merge(df_portad, on="folio", how="inner")

    # Map State code to name (optional for clarity, but we need the code for grouping)
    # The question asks for "each value of State", so we group by the 'ent' column directly.
    # ent values: 20 (Oaxaca) in sample, etc.

    # Merge with nna to get "Last 12 months number non-ag business owned/shared" (nna02)
    df_final = df_merged.merge(df_nna, on="folio", how="inner")

    # Define the columns we need to average
    # "Value bicycles" is ah04c_2
    # "Last 12 months number non-ag business owned/shared" is nna02

    # Calculate averages per State (ent)
    # Ignore missing values (NaN) automatically handled by mean()
    result = df_final.groupby("ent").agg(
        avg_bicycles=("ah04c_2", "mean"),
        avg_nna_business=("nna02", "mean")
    ).reset_index()

    # Rename columns for clarity (optional, but good practice)
    # The prompt doesn't specify output column names, but standard practice is descriptive.
    # Let's keep them descriptive or match the logic.
    # I will rename to match the question's intent.
    result.columns = ["state", "average_value_bicycles", "average_last_12_months_non_ag_business"]

    # Filter: Only include those whose average "Last 12 months number non-ag business owned/shared" > 1
    result = result[result["average_last_12_months_non_ag_business"] > 1.0]

    # Reorder columns to match typical output expectations if needed, but order doesn't strictly matter unless specified.
    # Let's ensure the order is logical.
    # state, average_value_bicycles, average_last_12_months_non_ag_business

    return result