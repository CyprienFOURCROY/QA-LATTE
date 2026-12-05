import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    
    # Filter households where Value electronic device? is Yes and value is not missing
    df_yes = df_ah[(df_ah["ah04e_1"] == 1) & (df_ah["ah04e_2"].notna())]
    
    # Compute mean Value electronic device per household
    household_means = df_yes.groupby("folio", as_index=False)["ah04e_2"].mean()
    household_means.rename(columns={"ah04e_2": "household_mean_value"}, inplace=True)
    
    # Merge with state information
    merged = household_means.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    
    # Aggregate by state
    agg = (
        merged.groupby("ent")
        .agg(
            average_value_electronic_device=("household_mean_value", "mean"),
            household_count=("folio", "nunique"),
        )
        .reset_index()
    )
    
    # Filter states with at least 10 households
    agg = agg[agg["household_count"] >= 10]
    
    # Sort by average value descending and take top 5
    result = agg.sort_values(
        by="average_value_electronic_device", ascending=False
    ).head(5)
    
    # Rename columns for output
    result = result.rename(columns={"ent": "State"})
    result = result[["State", "average_value_electronic_device", "household_count"]]
    
    return result