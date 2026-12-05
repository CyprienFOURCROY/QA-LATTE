import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Load the relevant tables
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    
    # Filter households based on the given conditions
    filtered_households = (
        df_portad
        .merge(df_ah, on="folio")
        .merge(df_crh, on="folio")
        .query("edad >= 25 & ah03d == 1 & crh02_1 == 1")
    )
    
    # Calculate the average "Last 12 months money value in pesos owed credit/loans" per state
    result = (
        filtered_households
        .groupby("ent")
        .agg({
            "crh02_2": ["mean", "count"]
        })
        .reset_index()
    )
    
    # Rename columns for clarity
    result.columns = ["state", "average_debt", "number_of_households"]
    
    # Sort by average debt in descending order and select top 5 states
    result = result.sort_values(by="average_debt", ascending=False).head(5)
    
    return result