import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Filter for Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad['ent'] == 20]

    # Calculate average age over Oaxaca households
    avg_age = df_oaxaca['edad'].mean()

    # Merge tables on folio
    df_merged = df_oaxaca.merge(df_su, on='folio', how='inner').merge(df_crh, on='folio', how='inner')

    # Filter for HHM use a plot/land for showing/farming/vegetable is Yes (su01 == 1)
    # and Which type of institution HHM have savings: Bank (crh01_1b == 2)
    df_filtered = df_merged[
        (df_merged['su01'] == 1) &
        (df_merged['crh01_1b'] == 2)
    ]

    # Filter for Age > Average Age
    df_result = df_filtered[df_filtered['edad'] > avg_age]

    # Select required columns
    result = df_result[['folio', 'edad', 'ent', 'su01', 'crh01_1b']]

    return result