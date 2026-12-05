import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households from Oaxaca
    oaxaca_households = df_portad[df_portad['ent'] == 20]

    # Merge with vlh table
    merged_df = pd.merge(oaxaca_households, df_vlh, on='folio')

    # Filter households with total times entered rob house/business/parcel since 2005 greater than 0
    filtered_df = merged_df[merged_df['vlh18a'] > 0]

    # Calculate average total times entered rob house/business/parcel since 2005
    avg_vlh18a = filtered_df['vlh18a'].mean()

    # Filter households with total times entered rob house/business/parcel since 2005 greater than average
    result_df = merged_df[(merged_df['vlh18a'] > avg_vlh18a) & (merged_df['ent'] == 20)]

    # Select first 10 households
    result_df = result_df.head(10)

    # Select required columns
    result_df = result_df[['folio', 'vlh18a', 'ent']]

    return result_df