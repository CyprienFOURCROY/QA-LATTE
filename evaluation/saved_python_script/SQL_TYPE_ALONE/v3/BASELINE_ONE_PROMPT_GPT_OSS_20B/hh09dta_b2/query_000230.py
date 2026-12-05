import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]
    
    # Merge tables on household ID
    df = df_ah.merge(df_in, on="folio", how="inner") \
              .merge(df_portad[["folio", "ent", "edad"]], on="folio", how="inner")
    
    # Filter households with motor vehicle and positive amount from Other Government Program
    df_filtered = df[(df["ah03d"] == 1) & (df["in02a10"] > 0)]
    
    # Group by state, compute average age and total amount
    result = (
        df_filtered
        .groupby("ent")
        .agg(average_age=("edad", "mean"), total_amount=("in02a10", "sum"))
        .reset_index()
        .sort_values("average_age", ascending=False)
        .head(5)
    )
    
    # Rename columns for clarity
    result = result.rename(columns={"ent": "State"})
    
    return result