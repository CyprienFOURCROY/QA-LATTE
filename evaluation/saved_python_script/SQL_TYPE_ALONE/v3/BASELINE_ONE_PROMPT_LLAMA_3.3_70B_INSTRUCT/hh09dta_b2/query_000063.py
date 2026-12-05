import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]

    # Filter households whose "State" is "Jalisco" and whose "Age Interviewed" is greater than 30
    jalisco_households = df_portad[(df_portad['ent'] == 14) & (df_portad['edad'] > 30)]

    # Merge with vlh table to get "Total times entered rob house/business/parcel since 2005"
    merged_df = pd.merge(jalisco_households, df_vlh, on='folio')

    # Compute average "Total times entered rob house/business/parcel since 2005"
    avg_vlh18a = merged_df['vlh18a'].mean()

    # Filter households whose "Total times entered rob house/business/parcel since 2005" is greater than the average
    filtered_df = merged_df[merged_df['vlh18a'] > avg_vlh18a]

    # Merge with in table to get "Amount received directly Other Government Program"
    merged_df_in = pd.merge(filtered_df, df_in, on='folio')

    # Compute average "Age Interviewed" and average "Amount received directly Other Government Program"
    avg_edad = filtered_df['edad'].mean()
    avg_in02a10 = merged_df_in['in02a10'].mean(skipna=True)

    return pd.DataFrame({
        "average_age": [avg_edad],
        "average_amount_received": [avg_in02a10]
    })