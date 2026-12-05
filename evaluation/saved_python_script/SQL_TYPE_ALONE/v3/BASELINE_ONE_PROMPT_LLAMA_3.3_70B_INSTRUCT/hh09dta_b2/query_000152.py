import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Which type of institution HHM have savings: Bank" is "Bank"
    df_crh_filtered = df_crh[(df_crh['crh01_1b'] == 2)]

    # Filter households whose "Age Interviewed" is greater than 35
    df_portad_filtered = df_portad[df_portad['edad'] > 35]

    # Merge the two filtered dataframes
    df_merged = pd.merge(df_crh_filtered, df_portad_filtered, left_on='folio', right_on='folio')

    # Filter households whose "How much money has the household paid in the last 12 months" is "Value"
    df_crh_value = df_crh[df_crh['crh03_1'] == 1]

    # Compute the average "Value money paid in pesos last 12 months" (ignoring missing values)
    avg_value = df_crh_value['crh03_2'].dropna().mean()

    # Filter households whose "Value money paid in pesos last 12 months" is less than the average
    df_merged_filtered = df_merged[df_merged['crh03_2'] < avg_value]

    # Select the required columns
    result = df_merged_filtered[['folio', 'edad', 'ent', 'crh03_2']]

    return result