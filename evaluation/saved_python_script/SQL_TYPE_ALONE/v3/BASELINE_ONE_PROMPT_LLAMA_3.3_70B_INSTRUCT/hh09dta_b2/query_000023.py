import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]

    # Filter households from Oaxaca
    df_oaxaca = df_portad[df_portad['ent'] == 20.0]

    # Merge with nna and crh tables
    df_oaxaca = pd.merge(df_oaxaca, df_nna, on='folio')
    df_oaxaca = pd.merge(df_oaxaca, df_crh, on='folio')

    # Filter households with non-ag business and value in credit/loans
    df_filtered = df_oaxaca[(df_oaxaca['nna01'] == 1.0) & (df_oaxaca['crh02_1'] == 1.0)]

    # Calculate average age for households from Oaxaca
    avg_age = df_oaxaca['edad'].mean()

    # Filter households with age greater than average
    df_above_avg_age = df_filtered[df_filtered['edad'] > avg_age]

    # Get the 5 households with the highest age
    df_result = df_above_avg_age.nlargest(5, 'edad')[['folio', 'edad']]

    return df_result