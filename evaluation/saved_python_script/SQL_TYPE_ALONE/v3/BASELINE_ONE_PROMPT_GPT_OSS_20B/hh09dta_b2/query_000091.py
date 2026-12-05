import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter households with Amount received directly Other Government Program > 0
    df_filtered = df_in[df_in["in02a10"] > 0].copy()
    
    # Merge with state information
    df_filtered = df_filtered.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    
    # Merge with Value living house
    df_filtered = df_filtered.merge(df_ah[["folio", "ah04a_2"]], on="folio", how="left")
    
    # Aggregate by state
    agg = (
        df_filtered.groupby("ent")
        .agg(
            average_value_living_house=("ah04a_2", "mean"),
            household_count=("folio", "nunique")
        )
        .reset_index()
    )
    
    # Filter states with average >= 50000
    agg = agg[agg["average_value_living_house"] >= 50000]
    
    # Get top 5 states by average value
    result = agg.sort_values(
        by="average_value_living_house", ascending=False
    ).head(5).rename(columns={"ent": "State"})
    
    return result[["State", "average_value_living_house", "household_count"]]