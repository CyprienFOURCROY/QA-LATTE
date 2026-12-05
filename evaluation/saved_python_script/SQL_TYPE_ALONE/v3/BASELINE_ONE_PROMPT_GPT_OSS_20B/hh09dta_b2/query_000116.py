import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_nna = tables["ii_nna"]
    
    # Merge tables on household ID
    df = df_portad.merge(df_su, on="folio", how="inner").merge(df_nna, on="folio", how="inner")
    
    # Filter households where HHM uses land (su01 == 1) and does NOT own non-ag business (nna01 == 2)
    df_filtered = df[(df["su01"] == 1) & (df["nna01"] == 2)]
    
    # Keep one row per household
    df_filtered = df_filtered.drop_duplicates(subset="folio")
    
    # Group by state and compute average expense in workers and household count
    df_group = (
        df_filtered.groupby("ent")
        .agg(
            average_expense_workers=("su237", "mean"),
            household_count=("folio", "nunique")
        )
        .reset_index()
    )
    
    # Apply filters: average >= 2000 and at least 50 households
    df_result = df_group[
        (df_group["average_expense_workers"] >= 2000) &
        (df_group["household_count"] >= 50)
    ].sort_values(
        by="average_expense_workers",
        ascending=False
    ).reset_index(drop=True)
    
    return df_result[["ent", "average_expense_workers", "household_count"]]