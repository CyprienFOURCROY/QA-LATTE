import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Filter households whose "State" is "Jalisco" and whose "Age Interviewed" is greater than 30
    filtered_df = df_portad[(df_portad["ent"] == 14) & (df_portad["edad"] > 30)]

    # Filter households whose "Total times entered rob house/business/parcel since 2005" is greater than the average
    avg_vlh18a = df_vlh["vlh18a"].mean()
    filtered_df = filtered_df[df_vlh["folio"].isin(filtered_df["folio"]) & (df_vlh["vlh18a"] > avg_vlh18a)]

    # Merge the filtered households with the "ii_in" table
    merged_df = pd.merge(filtered_df, df_in, on="folio")

    # Filter out missing values for "Amount received directly Other Government Program"
    merged_df = merged_df[~merged_df["in02a10_2"].isna()]

    # Compute the average "Age Interviewed" and "Amount received directly Other Government Program"
    avg_age = merged_df["edad"].mean()
    avg_in02a10_2 = merged_df["in02a10_2"].mean()

    return pd.DataFrame(
        {"average_age": [avg_age], "average_in02a10_2": [avg_in02a10_2]}
    )