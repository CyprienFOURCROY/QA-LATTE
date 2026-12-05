import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Merge with ii_in to get program amounts
    merged_in = pd.merge(oaxaca_households, df_in, on='folio', how='inner')

    # Filter for households with Amount received directly Other Government Program > 0
    filtered_in = merged_in[merged_in['in02a10'] > 0]

    # Merge with ii_su to get worker expenses
    merged_su = pd.merge(filtered_in, df_su, on='folio', how='inner')

    # Filter for households with Expense in workers > 0
    filtered_su = merged_su[merged_su['su237'] > 0]

    # Sort by Age Interviewed (edad) in descending order and take top 5
    top_5 = filtered_su.sort_values('edad', ascending=False).head(5)

    # Select relevant columns and rename for clarity
    result = top_5[['folio', 'edad']].rename(columns={'folio': 'household_id', 'edad': 'age_interviewed'})

    return result