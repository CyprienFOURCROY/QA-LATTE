import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Merge with su table to get land use information
    merged_su = pd.merge(oaxaca_households, df_su, on='folio', how='inner')
    land_use_yes = merged_su[merged_su['su01'] == 1.0]

    # Calculate average age of these households
    avg_age = land_use_yes['edad'].mean()

    # Filter households with bank savings
    merged_crh = pd.merge(land_use_yes, df_crh, on='folio', how='inner')
    bank_savings = merged_crh[merged_crh['crh01_1b'] == 2.0]

    # Filter by age > average age
    result = bank_savings[bank_savings['edad'] > avg_age]

    # Select required columns
    output = result[['folio', 'edad', 'ent', 'su01', 'crh01_1b']].copy()
    output.columns = ['Household ID', 'Age Interviewed', 'State', 'HHM use a plot/land for showing/farming/vegetable', 'Which type of institution HHM have savings: Bank']

    return output