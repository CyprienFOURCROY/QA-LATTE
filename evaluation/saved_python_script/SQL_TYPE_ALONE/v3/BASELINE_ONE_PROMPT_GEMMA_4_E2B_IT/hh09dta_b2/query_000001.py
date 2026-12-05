import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]

    # Step 1: Filter households where "Parcels/Owned Land" (su021) is "Yes" (1)
    df_su_owned = df_su[df_su['su021'] == 1].copy()

    # Step 2: Merge with ii_portad to get the State ('ent')
    df_merged = pd.merge(df_su_owned, df_portad, on='folio', how='inner')

    # Step 3: Merge with ii_crh to get the debt information ('crh04_2')
    df_final = pd.merge(df_merged, df_crh, on='folio', how='inner')

    # Step 4: Calculate the average "Value pesos total debts + interests" (crh04_2) grouped by State (ent)
    # We ignore missing values by default in .mean()
    avg_debts = df_final.groupby('ent')['crh04_2'].mean().reset_index()
    avg_debts.rename(columns={'crh04_2': 'average_debt'}, inplace=True)

    # Step 5: Filter for averages greater than 5000
    filtered_avg = avg_debts[avg_debts['average_debt'] > 5000]

    # Step 6: Identify the top 5 states
    result = filtered_avg.sort_values(by='average_debt', ascending=False).head(5)

    # Prepare the final output format
    # Select relevant columns: State (ent), average_debt, and count (size)
    output = result[['ent', 'average_debt']].copy()
    output['count'] = result.groupby('ent').size().reset_index(name='count')
    
    return output