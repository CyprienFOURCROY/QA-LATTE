import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]

    # Merge portad with inr on folio
    merged = pd.merge(df_portad, df_inr, on="folio", how="inner")

    # Calculate total meat sold across all columns (inr03c, inr04c)
    # Missing values count as 0
    merged['total_meat'] = merged['inr03c'].fillna(0) + merged['inr04c'].fillna(0)

    # Group by state (ent) and calculate average total meat sold per household
    result = merged.groupby('ent')['total_meat'].mean().reset_index()

    # Rename columns for clarity
    result.columns = ['State', 'Average_Total_Meat_Sold']

    return result