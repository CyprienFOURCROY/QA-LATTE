import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Merge the tables on 'folio'
    df = pd.merge(df_portad, df_crh, on='folio', how='inner')

    # Filter for households where "Last 12 months money owed credit/loans" (crh02_1) is "Value" (1)
    df_filtered = df[df['crh02_1'] == 1].copy()

    # Handle missing values in 'Last 12 months money value in pesos owed credit/loans' (crh02_2) by treating them as 0
    df_filtered['crh02_2'] = df_filtered['crh02_2'].fillna(0)

    # Group by State ('ent') and find the maximum 'crh02_2'
    max_debt_by_state = df_filtered.groupby('ent')['crh02_2'].max().reset_index()
    max_debt_by_state.rename(columns={'crh02_2': 'max_debt_value'}, inplace=True)

    # Sort and select the top 5 states
    top_5_states = max_debt_by_state.sort_values(by='max_debt_value', ascending=False).head(5)

    # Prepare the final output
    result = top_5_states[['ent', 'max_debt_value']]

    return result