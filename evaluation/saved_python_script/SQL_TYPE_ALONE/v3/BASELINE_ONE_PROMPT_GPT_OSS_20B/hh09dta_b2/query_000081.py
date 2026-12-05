import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    
    # Filter households where HHM owns living house? is "No" (ah03a == 3)
    df_no = df_ah[df_ah["ah03a"] == 3].drop_duplicates(subset="folio")
    
    # Merge with portad to get state and age
    df_merged = pd.merge(
        df_no[["folio"]],
        df_portad[["folio", "ent", "edad"]],
        on="folio",
        how="inner"
    )
    
    # Group by state, compute average age and count of households
    grouped = (
        df_merged.groupby("ent")
        .agg(average_age=("edad", "mean"), household_count=("folio", "count"))
        .reset_index()
    )
    
    # Keep states with at least 20 households
    filtered = grouped[grouped["household_count"] >= 20]
    
    # Get top 5 states by highest average age
    top5 = filtered.sort_values("average_age", ascending=False).head(5)
    
    # Rename columns for output
    result = top5[["ent", "average_age", "household_count"]].rename(
        columns={"ent": "State"}
    )
    
    return result