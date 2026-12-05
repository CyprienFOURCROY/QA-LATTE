import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]['folio'].unique()

    # Filter vlh data for Oaxaca households and get vlh18a (Total times entered rob since 2005)
    vlh_oaxaca = df_vlh[df_vlh['folio'].isin(oaxaca_households)][['folio', 'vlh18a']].dropna()

    # Calculate average of vlh18a for Oaxaca
    avg_vlh18a = vlh_oaxaca['vlh18a'].mean()

    # Filter households where vlh18a > average
    above_avg = vlh_oaxaca[vlh_oaxaca['vlh18a'] > avg_vlh18a]

    # Return the required columns
    result = above_avg[['folio', 'vlh18a']].rename(columns={'folio': 'Household ID', 'vlh18a': 'Total times entered rob house/business/parcel since 2005'})

    return result