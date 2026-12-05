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
    # "Total times entered rob house/business/parcel since 2005" (computed over all households whose "State" is "Jalisco" and whose "Age Interviewed" is greater than 30; ignoring missing values)
    avg_vlh18a = np.mean(df_vlh["vlh18a"][df_vlh["folio"].isin(filtered_df["folio"])])
    filtered_df = filtered_df[(filtered_df["folio"].isin(df_vlh["folio"])) & (df_vlh["vlh18a"] > avg_vlh18a)]

    # Merge the filtered households with the "ii_in" table
    merged_df = pd.merge(filtered_df, df_in, on="folio")

    # Compute the average "Age Interviewed" (computed over all these households)
    avg_age = np.mean(merged_df["edad"])

    # Compute the average "Amount received directly Other Government Program" (computed over all these households; ignoring missing values)
    avg_in01a10_2 = np.mean(merged_df["in01a10_2"][~merged_df["in01a10_2"].isna()])

    return pd.DataFrame(
        {"average_age": [avg_age], "average_in01a10_2": [avg_in01a10_2]}
    )