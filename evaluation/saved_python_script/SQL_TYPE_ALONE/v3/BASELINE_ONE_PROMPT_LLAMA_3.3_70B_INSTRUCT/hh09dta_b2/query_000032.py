import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Filter households whose "State" is "Oaxaca"
    df_portad_oaxaca = df_portad[df_portad['ent'] == 20.0]

    # Merge with ii_su and ii_crh
    df_merged = pd.merge(df_portad_oaxaca, df_su, on='folio')
    df_merged = pd.merge(df_merged, df_crh, on='folio')

    # Filter households whose "HHM use a plot/land for showing/farming/vegetable" is "Yes" and whose "Which type of institution HHM have savings: Bank" is "Bank"
    df_filtered = df_merged[(df_merged['su01'] == 1.0) & (df_merged['crh01_1b'] == 2.0)]

    # Compute average "Age Interviewed"
    avg_age = df_filtered['edad'].mean()

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed"
    df_result = df_filtered[df_filtered['edad'] > avg_age]

    # Select required columns
    df_result = df_result[['folio', 'edad', 'ent', 'su01', 'crh01_1b']]

    return df_result