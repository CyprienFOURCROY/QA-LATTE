import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_in = tables["ii_in"]

    # Filter households in Oaxaca (ent = 30)
    oaxaca_households = df_portad[df_portad['ent'] == 30.0]

    # Merge with ii_crh to get credit/loan information
    merged_crh = pd.merge(oaxaca_households, df_crh, on='folio', how='inner')
    filtered_crh = merged_crh[merged_crh['crh02_1'] == 1.0]  # "Value" for money owed

    # Merge with ii_in to get Liconsa Milk information
    merged_in = pd.merge(filtered_crh, df_in, on='folio', how='inner')
    filtered_in = merged_in[merged_in['in03a'] == 3.0]  # "No" for Liconsa Milk

    # Sort by age and get the 5 youngest
    sorted_by_age = filtered_in.sort_values('edad')
    top_5 = sorted_by_age.head(5)

    # Select relevant columns and rename for clarity
    result = top_5[['folio', 'ls', 'edad']].rename(columns={'folio': 'household_id', 'ls': 'individual_id', 'edad': 'age_interviewed'})

    return result