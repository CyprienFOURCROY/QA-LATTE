import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]

    # Filter households whose "State" is "Oaxaca"
    df_portad_filtered = df_portad[df_portad['ent'] == 20.0]

    # Filter households for which the answer to "Feel safe at home?" is "Unsafe" or "Very unsafe"
    df_vlh_filtered = df_vlh[(df_vlh['vlh04'] == 3.0) | (df_vlh['vlh04'] == 4.0)]

    # Filter households for which the answer to "HHM owns living house?" is "Yes"
    df_ah_filtered = df_ah[df_ah['ah03a'] == 1.0]

    # Merge the filtered DataFrames
    df_merged = pd.merge(df_portad_filtered, df_vlh_filtered, on='folio')
    df_merged = pd.merge(df_merged, df_ah_filtered, on=['folio', 'ls'])

    # Filter households whose "Value living house" is greater than the average "Value living house"
    average_value = df_merged['ah04a_2'].mean(skipna=True)
    df_result = df_merged[df_merged['ah04a_2'] > average_value]

    # Select the required columns
    df_result = df_result[['folio', 'ls', 'ah04a_2']]

    return df_result