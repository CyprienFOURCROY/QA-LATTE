import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Filter individuals who answered "Value in pesos" for pension
    df_pension = df_in[df_in["in01e_1"] == 1].copy()
    # Treat missing amounts as 0
    df_pension["in01e_2"] = df_pension["in01e_2"].fillna(0)
    
    # Sum pension amounts per household
    household_totals = (
        df_pension.groupby("folio", as_index=False)["in01e_2"]
        .sum()
        .rename(columns={"in01e_2": "total_pension"})
    )
    
    # Get state per household (unique mapping)
    df_state = df_portad[["folio", "ent"]].drop_duplicates(subset="folio")
    
    # Merge totals with state
    merged = household_totals.merge(df_state, on="folio", how="left")
    
    # Compute average total pension per state
    result = (
        merged.groupby("ent", as_index=False)["total_pension"]
        .mean()
        .rename(columns={"total_pension": "average_pension"})
        .sort_values("average_pension", ascending=False)
        .reset_index(drop=True)
    )
    
    return result