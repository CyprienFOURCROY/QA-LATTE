import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households from Oaxaca
    df_oaxaca = df_portad[df_portad['ent'] == 20]

    # Merge with vlh table
    df_oaxaca_vlh = pd.merge(df_oaxaca, df_vlh, on='folio')

    # Compute average "Total times entered rob house/business/parcel" for Oaxaca
    avg_vlh18 = df_oaxaca_vlh['vlh18'].mean()

    # Filter households with "Total times entered rob house/business/parcel" greater than average
    df_result = df_portad.merge(df_vlh, on='folio')
    df_result = df_result[(df_result['vlh18'] > avg_vlh18) & (~df_result['vlh18'].isna())]

    # Select required columns
    df_result = df_result[['folio', 'ent', 'edad', 'vlh18', 'vlh04']]

    return df_result