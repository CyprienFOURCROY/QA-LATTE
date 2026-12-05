import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Filter households with Parcels/Owned Land = Yes
    su_filtered = df_su[df_su['su021'] == 1.0]

    # Merge with income data to get households with Total income received sale machinary = Value in pesos
    merged_in = pd.merge(su_filtered, df_in, on='folio', how='inner')
    income_filtered = merged_in[merged_in['in01i_1'] == 1.0]

    # Get all households where How much money has the household paid in the last 12 months is Value
    crh_paid = df_crh[df_crh['crh03_1'] == 1.0]

    # Calculate average of Value money paid in pesos last 12 months
    avg_paid = crh_paid['crh03_2'].mean()

    # Filter households with Value money paid in pesos last 12 months < average
    crh_filtered = crh_paid[crh_paid['crh03_2'] < avg_paid]

    # Merge with previous filtered data
    final_merge = pd.merge(income_filtered, crh_filtered, on='folio', how='inner')

    # Merge with portad to get Age Interviewed
    result = pd.merge(final_merge, df_portad, on='folio', how='inner')

    # Select required columns
    output = result[['folio', 'edad']].rename(columns={'folio': 'Household ID', 'edad': 'Age Interviewed'})

    return output