import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter for Oaxaca (ent = 20) in ii_portad
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Merge with ii_nna to get nna01 and nna02
    merged_nna = pd.merge(oaxaca_households, df_nna, on='folio', how='left')

    # Filter for households where HHM owns/shares non-ag business (nna01 == 1.0)
    non_ag_business = merged_nna[merged_nna['nna01'] == 1.0]

    # Merge with ii_ah to get ah04a_2 (Value living house)
    merged_ah = pd.merge(non_ag_business, df_ah, on=['folio', 'ls'], how='left')

    # Calculate average value of living house for Oaxaca households with non-ag business
    avg_value = merged_ah['ah04a_2'].mean()

    # Filter for households where Value living house > average
    filtered_households = merged_ah[merged_ah['ah04a_2'] > avg_value]

    # Sort by Value living house descending and take top 4
    top_households = filtered_households.sort_values('ah04a_2', ascending=False).head(4)

    # Select required columns and rename
    result = top_households[['folio', 'ah04a_2']].rename(columns={'folio': 'Household ID', 'ah04a_2': 'Value living house'})

    return result