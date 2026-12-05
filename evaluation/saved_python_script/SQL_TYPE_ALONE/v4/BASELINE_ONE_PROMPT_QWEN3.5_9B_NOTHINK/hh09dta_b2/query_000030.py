import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Calculate average age across all households
    avg_age_overall = df_portad["edad"].mean()

    # Filter households based on conditions:
    # 1. "HHM owns other assets?" (ah03n) is "Yes" (1)
    # 2. "Do you know family/friend who has been robbed house/business in the last 12 months?" (vlh10a) is "Yes" (1)
    # 3. "Age Interviewed" (edad) > average "Age Interviewed"
    
    # Note: The sample data shows 'ah03n' and 'vlh10a' as float32 with values like 1.0 or nan.
    # We assume 1.0 represents "Yes".
    
    mask_assets = df_ah["ah03n"] == 1.0
    mask_robbery = df_vlh["vlh10a"] == 1.0
    mask_age = df_portad["edad"] > avg_age_overall

    # Merge tables on 'folio'
    df_merged = df_portad.merge(df_ah, on="folio", how="inner")
    df_merged = df_merged.merge(df_vlh, on="folio", how="inner")

    # Apply filters
    df_filtered = df_merged[mask_assets] & mask_robbery & mask_age

    # Group by 'ent' (State) and calculate average age and count
    result = df_filtered.groupby("ent", as_index=False).agg(
        average_age=("edad", "mean"),
        count=("edad", "count")
    )

    # Sort by average_age descending
    result = result.sort_values(by="average_age", ascending=False)

    return result