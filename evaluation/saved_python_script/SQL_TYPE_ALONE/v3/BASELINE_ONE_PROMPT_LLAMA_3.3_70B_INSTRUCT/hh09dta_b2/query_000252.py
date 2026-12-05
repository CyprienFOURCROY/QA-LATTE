import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter df_crh to get the average "Last 12 months money value in pesos owed credit/loans"
    df_crh_filtered = df_crh[df_crh['crh02_1'] == 1]
    average_value = df_crh_filtered['crh02_2'].mean()

    # Filter df_portad to get the households from "Oaxaca"
    df_portad_oaxaca = df_portad[df_portad['ent'] == 20]

    # Merge df_portad_oaxaca with df_crh
    df_merged = pd.merge(df_portad_oaxaca, df_crh, on='folio')

    # Filter df_merged to get the households whose "Last 12 months money owed credit/loans" is "Value"
    # and whose "Last 12 months money value in pesos owed credit/loans" is greater than the average
    df_result = df_merged[(df_merged['crh02_1'] == 1) & (df_merged['crh02_2'] > average_value)]

    # Select the required columns
    df_result = df_result[['folio', 'ent', 'crh02_2']]

    return df_result