import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]
    
    # Households where HHM owns an electronic device (Yes = 1)
    households_elec = df_ah[df_ah["ah03e"] == 1]["folio"].unique()
    
    # Households where "Feel safe at home?" is Unsafe (3) or Very unsafe (4)
    df_vlh_filtered = df_vlh[
        (df_vlh["vlh04"].isin([3, 4])) &
        (df_vlh["folio"].isin(households_elec))
    ]
    
    # Ignore missing values in "Number of times robbed in HH" (vlh13)
    df_vlh_filtered = df_vlh_filtered.dropna(subset=["vlh13"])
    
    # Merge with portad to get the state (ent)
    df_merged = df_vlh_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    
    # Compute average number of times robbed per state
    df_group = df_merged.groupby("ent", as_index=False)["vlh13"].mean()
    
    # Get top 3 states by average
    df_top3 = df_group.sort_values("vlh13", ascending=False).head(3)
    
    # Return result with desired column names
    return pd.DataFrame(
        {
            "State": df_top3["ent"],
            "average_robbed": df_top3["vlh13"]
        }
    )