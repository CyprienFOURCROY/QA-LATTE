import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]
    
    # Keep only individuals aged 18 or older
    df_age = df_portad[df_portad["edad"] >= 18]
    
    # Merge with household-level data
    df = df_age.merge(df_su[["folio", "su01"]], on="folio", how="inner")
    df = df.merge(df_ah[["folio", "ah03a", "ah04e_2", "ent"]], on="folio", how="inner")
    
    # Apply household conditions
    df = df[(df["su01"] == 1) & (df["ah03a"] == 3)]
    
    # Deduplicate households
    df_households = df.drop_duplicates(subset=["folio"])
    
    # Aggregate by state
    agg = (
        df_households.groupby("ent")
        .agg(
            household_count=("folio", "nunique"),
            avg_value_electronic_device=("ah04e_2", "mean")
        )
        .reset_index()
    )
    
    # Filter states with at least 10 households
    agg = agg[agg["household_count"] >= 10]
    
    # Sort by average value descending and take top 5
    result = agg.sort_values(
        by="avg_value_electronic_device", ascending=False
    ).head(5).reset_index(drop=True)
    
    # Rename columns for clarity
    result = result.rename(
        columns={
            "ent": "State",
            "avg_value_electronic_device": "average_value_electronic_device",
            "household_count": "household_count"
        }
    )
    
    return result