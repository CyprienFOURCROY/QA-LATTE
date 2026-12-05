import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Step 1: Calculate average age for households where "HHM owns bicycles?" (ah03c) is "Yes" (1)
    # ah03c: 1 = Yes, 3 = No
    mask_bikes = df_ah['ah03c'] == 1.0
    avg_age_bikes = df_portad.loc[mask_bikes, 'edad'].mean()

    # Step 2: Filter households where "HHM owns/shares non-ag business" (nna01) is "Yes" (1)
    mask_nna_yes = df_nna['nna01'] == 1.0

    # Step 3: Filter households where "Last 12 months received Liconsa Milk?" (in03a) is "Yes" (1)
    # in03a: 1 = Yes, 3 = No, 8 = DK
    mask_liconsa_yes = df_in['in03a'] == 1.0

    # Step 4: Combine masks to get the subset of households meeting all criteria
    # We need to join on 'folio'
    df_filtered = df_portad.merge(df_nna[['folio', 'nna01']], on='folio', how='inner')
    df_filtered = df_filtered.merge(df_in[['folio', 'in03a']], on='folio', how='inner')

    # Apply the specific value filters
    df_filtered = df_filtered[df_filtered['nna01'] == 1.0]
    df_filtered = df_filtered[df_filtered['in03a'] == 1.0]

    # Step 5: Filter by age > average_age_bikes
    df_filtered = df_filtered[df_filtered['edad'] > avg_age_bikes]

    # Step 6: Sort by age descending and take top 10
    result = df_filtered.sort_values(by='edad', ascending=False).head(10)

    # Select required columns and rename for clarity if needed, but prompt asks for "Household ID" and "Age Interviewed"
    # The column names are 'folio' and 'edad'
    result = result[['folio', 'edad']]
    result.columns = ['Household ID', 'Age Interviewed']

    return result