import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    
    # Replace missing values with 0 for electronic device value
    df_ah["value_electronic"] = df_ah["ah04e_2"].fillna(0)
    
    # Sum per household
    df_household = df_ah.groupby("folio", as_index=False)["value_electronic"].sum()
    
    # Merge with state information
    df_merged = df_household.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    
    # Compute average per state
    df_state_avg = df_merged.groupby("ent", as_index=False)["value_electronic"].mean()
    
    # Find state with highest average
    max_idx = df_state_avg["value_electronic"].idxmax()
    max_row = df_state_avg.loc[max_idx]
    
    return pd.DataFrame(
        {
            "ent": [max_row["ent"]],
            "average_value_electronic_device": [max_row["value_electronic"]],
        }
    )