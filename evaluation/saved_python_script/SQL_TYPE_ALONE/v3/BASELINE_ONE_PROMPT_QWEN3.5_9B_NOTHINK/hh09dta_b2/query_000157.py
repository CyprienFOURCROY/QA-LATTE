import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    # Filter households where "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # Join on 'folio'
    merged = df_portad.merge(df_nna, on='folio', how='inner')
    filtered = merged[merged['nna01'] == 1.0]

    # Calculate the average of "Total times entered rob house/business/parcel since 2005" (vlh18a)
    # ignoring missing values
    avg_rob = filtered['vlh18a'].mean()

    # Filter households where vlh18a > avg_rob
    result = filtered[filtered['vlh18a'] > avg_rob]

    # Select required columns: Household ID (folio), State (ent), and the robbery count (vlh18a)
    # Note: 'ent' is a float32 code, we return it as is per instructions to use only columns present
    final_df = result[['folio', 'ent', 'vlh18a']]

    return final_df