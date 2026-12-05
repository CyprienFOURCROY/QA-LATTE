import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Compute average age per household
    household_age = (
        df_portad
        .groupby("folio", as_index=False)["edad"]
        .mean()
        .rename(columns={"edad": "avg_age"})
    )
    
    # Overall average age across households
    overall_avg = household_age["avg_age"].mean()
    
    # Filter households with age greater than overall average
    filtered = household_age[household_age["avg_age"] > overall_avg]
    
    # Merge with in table to get amount received directly Other Government Program
    merged = filtered.merge(df_in[["folio", "in02a10"]], on="folio", how="left")
    
    # Keep households with amount > 0
    merged = merged[merged["in02a10"] > 0]
    
    # Get top 4 households by amount
    result = (
        merged
        .sort_values("in02a10", ascending=False)
        .head(4)
        .rename(columns={
            "folio": "Household ID",
            "avg_age": "Age Interviewed",
            "in02a10": "Amount received directly Other Government Program"
        })
        [["Household ID", "Age Interviewed", "Amount received directly Other Government Program"]]
    )
    
    return result