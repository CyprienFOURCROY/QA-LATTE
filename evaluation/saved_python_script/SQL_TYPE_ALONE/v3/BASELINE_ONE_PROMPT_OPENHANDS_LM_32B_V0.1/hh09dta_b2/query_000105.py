import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]

    # Filter households based on conditions
    filtered_households = (
        df_portad
        .merge(df_nna, on="folio")
        .merge(df_crh, on="folio")
        .query("nna01 == 1 & crh04_1 == 1 & crh04_2 > 0 & edad >= 30")
    )

    # Group by state and calculate required metrics
    result = (
        filtered_households
        .groupby("ent")
        .agg({"crh04_2": ["mean", "count"]})
        .reset_index()
    )
    
    # Rename columns for clarity
    result.columns = ["state", "average_debt", "number_of_households"]
    
    # Sort by average debt in descending order and select top 10
    result = result.sort_values(by="average_debt", ascending=False).head(10)
    
    return result