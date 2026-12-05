import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households in Oaxaca
    oaxaca_households = df_portad[df_portad['ent'] == 20]

    # Merge with vlh table
    merged_df = pd.merge(oaxaca_households, df_vlh, on='folio')

    # Compute average total times entered rob house/business/parcel since 2005
    avg_vlh18a = merged_df['vlh18a'].mean(skipna=True)

    # Filter households with total times entered rob house/business/parcel since 2005 greater than average
    result_df = merged_df[merged_df['vlh18a'] > avg_vlh18a][['folio', 'vlh18a']]

    return result_df