import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    
    # Keep only rows where motor vehicle is owned
    df_mv = df_ah[df_ah["ah03d"] == 1].copy()
    
    # For each household keep the first non‑missing value of the motor car value
    def first_non_nan(series):
        non_nan = series.dropna()
        return non_nan.iloc[0] if not non_nan.empty else np.nan
    
    df_household = df_mv.groupby("folio", as_index=False).agg(
        {"ah04d1_2": first_non_nan}
    )
    
    # Merge with state information
    df_merged = df_household.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    
    # Compute counts and averages per state
    result = (
        df_merged.groupby("ent")
        .agg(
            HouseholdCount=("folio", "count"),
            AvgValueMotorCar=("ah04d1_2", "mean")
        )
        .reset_index()
    )
    
    # Keep only states with more than 100 households
    result = result[result["HouseholdCount"] > 100]
    
    # Sort by average motor car value descending
    result = result.sort_values("AvgValueMotorCar", ascending=False)
    
    # Rename columns for clarity
    result = result.rename(columns={"ent": "State"})
    
    return result