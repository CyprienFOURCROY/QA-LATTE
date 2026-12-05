import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter for Distrito Federal households that own living house
    df_df_own_house = df_portad.merge(df_ah, on=['folio', 'ls'], how='inner')
    df_df_own_house = df_df_own_house[
        (df_df_own_house['ent'] == 9) &  # Distrito Federal
        (df_df_own_house['ah03a'] == 1)  # HHM owns living house
    ]

    # Calculate average value of living house in Distrito Federal
    avg_value_df = df_df_own_house['ah04a_2'].mean()

    # Filter for Oaxaca households that own living house
    df_oax_own_house = df_portad.merge(df_ah, on=['folio', 'ls'], how='inner')
    df_oax_own_house = df_oax_own_house[
        (df_oax_own_house['ent'] == 20) &  # Oaxaca
        (df_oax_own_house['ah03a'] == 1)  # HHM owns living house
    ]

    # Filter for Oaxaca households with value greater than DF average
    result = df_oax_own_house[
        df_oax_own_house['ah04a_2'] > avg_value_df
    ][['folio', 'ent', 'ah04a_2']]

    # Rename columns for output
    result = result.rename(columns={
        'folio': 'Household ID',
        'ent': 'State',
        'ah04a_2': 'Value living house'
    })

    return result