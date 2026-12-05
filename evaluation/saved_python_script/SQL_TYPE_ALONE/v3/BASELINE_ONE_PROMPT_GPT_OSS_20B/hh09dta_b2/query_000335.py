import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]
    
    # Filter households with motor vehicle and motor car
    df_filtered = df_ah[(df_ah["ah03d"] == 1) & (df_ah["ah03d1"] == 1)]
    
    # Merge with se and nna tables
    df = df_filtered.merge(df_se[["folio", "se01e"]], on="folio", how="inner")
    df = df.merge(df_nna[["folio", "nna02"]], on="folio", how="inner")
    
    # Exclude households with missing se01e
    df = df[df["se01e"].notna()]
    
    # Treat missing nna02 as 0
    df["nna02_filled"] = df["nna02"].fillna(0)
    
    # Group by se01e and nna02_filled
    agg = (
        df.groupby(["se01e", "nna02_filled"])
        .agg(
            average_value_motor_car=("ah04d1_2", "mean"),
            household_count=("folio", "count")
        )
        .reset_index()
    )
    
    # Rename column for clarity
    agg = agg.rename(columns={"nna02_filled": "nna02"})
    
    # Sort by average_value_motor_car descending and take top 10
    agg = agg.sort_values("average_value_motor_car", ascending=False).head(10)
    
    # Add total_nna02_per_household column (same as nna02)
    agg["total_nna02_per_household"] = agg["nna02"]
    
    # Return the result with selected columns
    return agg[["se01e", "nna02", "average_value_motor_car", "total_nna02_per_household", "household_count"]]