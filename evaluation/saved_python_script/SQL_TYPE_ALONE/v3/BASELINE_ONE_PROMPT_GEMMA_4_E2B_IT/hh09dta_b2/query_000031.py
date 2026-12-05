import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge the tables on 'folio'
    df = pd.merge(df_portad, df_vlh, on='folio', how='inner')

    # Calculate the required statistics grouped by 'ent' (State)
    # 1. Average "Total times entered rob house/business/parcel since 2005" (vlh18a)
    # 2. Average "Age Interviewed" (edad)
    # 3. Number of households (count of folio)

    agg_df = df.groupby('ent').agg(
        avg_vlh18a=('vlh18a', 'mean'),
        avg_edad=('edad', 'mean'),
        n_households=('folio', 'count')
    ).reset_index()

    # Filter based on the condition: average "Total times entered rob house/business/parcel since 2005" > 0.05
    filtered_df = agg_df[agg_df['avg_vlh18a'] > 0.05].copy()

    # Sort the results from the highest to the lowest average "Total times entered rob house/business/parcel since 2005"
    result = filtered_df.sort_values(by='avg_vlh18a', ascending=False)

    return result