import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Filter for Oaxaca state (ent = 20)
    oaxaca_portad = df_portad[df_portad['ent'] == 20.0]

    # Merge with ii_ah to get household info
    oaxaca_ah = pd.merge(oaxaca_portad, df_ah, on=['folio', 'ls'], how='inner')

    # Calculate average of vlh18a (Total times entered rob since 2005) for Oaxaca
    avg_rob = oaxaca_ah['vlh18a'].mean()

    # Filter households with vlh18a > average
    above_avg = oaxaca_ah[oaxaca_ah['vlh18a'] > avg_rob]

    # Merge with ii_vlh to get safety information
    result = pd.merge(above_avg, df_vlh, on=['folio', 'ls'], how='inner')

    # Select required columns
    output = result[['folio', 'ent', 'edad', 'vlh18a', 'vlh04']]

    # Rename columns for clarity
    output.columns = ['Household ID', 'State', 'Age Interviewed', 'Total times entered rob house/business/parcel', 'Feel safe at home?']

    return output