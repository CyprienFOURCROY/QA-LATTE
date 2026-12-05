import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]

    # Merge tables on 'folio'
    df = df_portad.merge(df_crh, on='folio', how='inner')
    df = df.merge(df_nna, on='folio', how='inner')

    # Filter for "HHM owns/shares non-ag business" == "Yes" (nna01 == 1)
    df_filtered = df[df['nna01'] == 1.0]

    # Filter for "How much money has the household paid in the last 12 months" == "Value" (crh03_1 == 1)
    # and ignore missing values (crh03_2 is NaN if crh03_1 is not 1 or if value is missing)
    df_paid = df[df['crh03_1'] == 1.0]

    # Calculate average "Value money paid in pesos last 12 months" (crh03_2)
    # ignoring missing values (NaN)
    avg_paid = df_paid['crh03_2'].mean()

    # Filter the "Yes" households where their paid amount is greater than the average
    result = df_filtered[df_filtered['crh03_2'] > avg_paid]

    # Select required columns: "Household ID" (folio) and "Value money paid in pesos last 12 months" (crh03_2)
    result = result[['folio', 'crh03_2']]

    return result