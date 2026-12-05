import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]

    # Calculate average age
    avg_age = df_portad["edad"].mean()

    # Filter households where HHM owns electronic device and age is greater than average age
    filtered_df = df_portad.merge(df_ah, on="folio")
    filtered_df = filtered_df[(filtered_df["ah03e"] == 1) & (filtered_df["edad"] > avg_age)]

    # Get top 9 households with highest age
    top_9_households = filtered_df.nlargest(9, "edad")

    # Merge with vlh table to get "Feel safe at home?"
    top_9_households = top_9_households.merge(df_vlh, on="folio")

    # Select required columns
    result_df = top_9_households[["folio", "edad", "vlh04"]]

    return result_df