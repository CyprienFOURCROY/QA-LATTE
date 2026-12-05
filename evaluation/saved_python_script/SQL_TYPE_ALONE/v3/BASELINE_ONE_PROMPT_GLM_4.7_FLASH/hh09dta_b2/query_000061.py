import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract the necessary tables
    portad = tables["ii_portad"]
    ah = tables["ii_ah"]
    
    # Filter households where "Value electronic device?" is "Yes" (value 1)
    # Based on metadata: ah04e_1: 1: Yes, 8: DK
    valid_households = ah[ah["ah04e_1"] == 1]
    
    # Join the portad table (individuals) with the valid households to get state and age
    # We only need the folio from the valid households for the join
    merged = portad.merge(valid_households[["folio"]], on="folio", how="inner")
    
    # Group by State (ent) to calculate average age and count of households
    result = merged.groupby("ent").agg(
        average_age=("edad", "mean"),
        num_households=("folio", "nunique")
    ).reset_index()
    
    # Sort by average age in descending order
    result = result.sort_values(by="average_age", ascending=False)
    
    # Return the top 10
    return result.head(10)