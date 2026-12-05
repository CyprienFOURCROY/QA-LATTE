import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]
    
    # Keep households where HHM owns living house (Yes)
    df_ah_yes = df_ah[df_ah["ah03a"] == 1]
    
    # Average Value living house per household
    df_value = (
        df_ah_yes.groupby("folio")["ah04a_2"]
        .mean()
        .reset_index(name="avg_value_living_house")
    )
    
    # Average Amount received directly Other Government Program per household
    df_in_amount = (
        df_in.groupby("folio")["in02a10"]
        .mean()
        .reset_index(name="avg_in02a10")
    )
    
    # Merge household-level metrics
    df_household = (
        df_value.merge(df_in_amount, on="folio", how="left")
        .merge(df_portad[["folio", "ent"]], on="folio", how="left")
    )
    
    # Filter states with average Value living house > 150000
    df_filtered = df_household[df_household["avg_value_living_house"] > 150000]
    
    # Aggregate by state
    df_state = (
        df_filtered.groupby("ent")
        .agg(
            avg_amount_received_directly_other_government_program=("avg_in02a10", "mean"),
            avg_value_living_house=("avg_value_living_house", "mean"),
            num_households=("folio", "count")
        )
        .reset_index()
        .sort_values("avg_amount_received_directly_other_government_program", ascending=False)
        .head(5)
        .rename(columns={"ent": "State"})
    )
    
    return df_state