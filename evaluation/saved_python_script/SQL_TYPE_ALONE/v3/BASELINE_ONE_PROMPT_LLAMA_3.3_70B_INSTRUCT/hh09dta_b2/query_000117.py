import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_crh_filtered = df_crh[df_crh['crh02_1'] == 1]

    # Compute average "Last 12 months money value in pesos owed credit/loans" (ignoring missing values)
    avg_value = df_crh_filtered['crh02_2'].mean()

    # Filter households whose "Last 12 months money value in pesos owed credit/loans" is greater than the average
    df_crh_filtered = df_crh_filtered[df_crh_filtered['crh02_2'] > avg_value]

    # Sort households by "Last 12 months money value in pesos owed credit/loans" in descending order
    df_crh_filtered = df_crh_filtered.sort_values(by='crh02_2', ascending=False)

    # Select top 10 households
    df_crh_top10 = df_crh_filtered.head(10)

    # Merge with ii_portad to get "State"
    df_result = pd.merge(df_crh_top10, df_portad, on='folio')

    # Select required columns
    df_result = df_result[['folio', 'ent', 'crh02_2']]

    # Rename columns
    df_result = df_result.rename(columns={'folio': 'Household ID', 'ent': 'State', 'crh02_2': 'Last 12 months money value in pesos owed credit/loans'})

    return df_result