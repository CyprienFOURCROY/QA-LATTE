import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_se = tables["ii_se"]
    
    # Merge tables on 'folio'
    df = pd.merge(df_portad, df_su, on="folio", how="inner")
    df = pd.merge(df, df_se, on="folio", how="inner")
    
    # Filter households: lost total crop == Yes (1) and expense in seeds > 0
    df_filtered = df[(df["se01e"] == 1) & (df["su234"] > 0)]
    
    # Group by state (ent) and compute average expense and count
    agg = df_filtered.groupby("ent").agg(
        Average_Expense_in_seeds=("su234", "mean"),
        Household_Count=("su234", "count")
    ).reset_index()
    
    # Sort by average expense descending and take top 5
    result = agg.sort_values("Average_Expense_in_seeds", ascending=False).head(5)
    
    # Rename columns to match requested output
    result = result.rename(columns={"ent": "State"})
    
    return result