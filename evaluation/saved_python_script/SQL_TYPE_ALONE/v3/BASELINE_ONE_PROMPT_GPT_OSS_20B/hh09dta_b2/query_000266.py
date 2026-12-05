import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Merge on household ID
    df = df_portad.merge(df_crh, on="folio", how="inner")
    
    # Filter households: not "Did not incur debts" (crh02_1 != 2) and rel == 20
    df_filtered = df[(df["crh02_1"] != 2) & (df["rel"] == 20)]
    
    # Group by state (ent)
    grouped = df_filtered.groupby("ent")
    
    # Compute average of crh04_2 ignoring NaNs and count of households
    result = grouped.agg(
        average_crh04_2=("crh04_2", lambda x: x.mean(skipna=True)),
        count=("folio", "size")
    ).reset_index()
    
    # Filter states with average > 5000 and at least 10 households
    result = result[(result["average_crh04_2"] > 5000) & (result["count"] >= 10)]
    
    # Sort by average descending and take top 5
    result = result.sort_values("average_crh04_2", ascending=False).head(5)
    
    # Rename columns for clarity
    result = result.rename(columns={"ent": "State", "average_crh04_2": "Average_Value_Pesos_Total_Debts_Interests", "count": "Household_Count"})
    
    return result.reset_index(drop=True)