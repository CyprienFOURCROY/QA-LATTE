import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households that own a motor vehicle and have incurred debts in the last 12 months
    filtered_ah = df_ah[df_ah["ah03d"] == 1]
    filtered_crh = df_crh[df_crh["crh02_1"] == 1]

    # Merge the filtered DataFrames on 'folio' and 'ls'
    merged_df = pd.merge(filtered_ah, filtered_crh, on=["folio", "ls"])
    merged_df = pd.merge(merged_df, df_portad, on=["folio", "ls"])

    # Group by 'ent' (state) and calculate the average age
    result = merged_df.groupby("ent")["edad"].mean().reset_index()

    # Filter states where the average age is greater than 30
    result = result[result["edad"] > 30]

    return result