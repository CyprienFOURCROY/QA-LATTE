import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Merge with ii_su to get credit/loan information
    merged = pd.merge(oaxaca_households, df_su, on='folio', how='inner')

    # Filter households where credit/loans in last 12 months is "Value" (crh02_1 == 1)
    value_debt = merged[merged['su01'] == 1.0]

    # Calculate average of crh02_2 (money value in pesos owed) for all households with crh02_1 == 1
    avg_debt = df_su[df_su['su01'] == 1.0]['crh02_2'].mean()

    # Filter households where crh02_2 > average and crh02_1 == 1
    result = value_debt[value_debt['crh02_2'] > avg_debt]

    # Select required columns
    output = result[['folio', 'ent', 'crh02_2']].rename(columns={'folio': 'Household ID', 'ent': 'State', 'crh02_2': 'Last 12 months money value in pesos owed credit/loans'})

    return output