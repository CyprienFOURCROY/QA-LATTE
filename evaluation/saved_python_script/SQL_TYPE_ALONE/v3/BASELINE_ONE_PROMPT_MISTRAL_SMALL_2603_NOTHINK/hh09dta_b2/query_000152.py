import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households with savings in bank
    bank_savings = df_crh[df_crh['crh01_1b'] == 2.0]

    # Merge with portad to get age and state
    merged = pd.merge(bank_savings, df_portad, on='folio')

    # Filter age > 35
    merged = merged[merged['edad'] > 35]

    # Calculate average value paid for households that paid something
    paid_something = df_crh[df_crh['crh03_1'] == 1.0]
    avg_paid = paid_something['crh03_2'].mean()

    # Filter households with value paid less than average
    result = merged[merged['crh03_2'] < avg_paid]

    # Select required columns
    output = result[['folio', 'edad', 'ent', 'crh03_2']]

    # Rename columns for output
    output.columns = ['Household ID', 'Age Interviewed', 'State', 'Value money paid in pesos last 12 months']

    return output