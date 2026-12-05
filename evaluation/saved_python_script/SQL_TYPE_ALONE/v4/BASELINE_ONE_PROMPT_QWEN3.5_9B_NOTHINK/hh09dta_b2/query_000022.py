import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Map column names based on schema and metadata
    # Parcels/Owned Land: su021 (1: Yes)
    # Total income received sale machinary?: in01i_1 (1: Value in pesos)
    # How much money has the household paid in the last 12 months: crh03_1 (1: Value)
    # Value money paid in pesos last 12 months: crh03_2

    # Step 1: Filter households based on conditions
    # Condition A: Parcels/Owned Land is "Yes" (su021 == 1)
    # Condition B: Total income received sale machinary? is "Value in pesos" (in01i_1 == 1)
    # Condition C: How much money has the household paid in the last 12 months is "Value" (crh03_1 == 1)
    
    mask_a = df_su['su021'] == 1
    mask_b = df_in['in01i_1'] == 1
    mask_c = df_crh['crh03_1'] == 1

    # Combine masks to get the subset of households meeting all three conditions
    # Note: We need to align these by 'folio'
    df_filtered = df_portad.merge(
        df_su[mask_a], on='folio', how='inner'
    ).merge(
        df_in[mask_b], on='folio', how='inner'
    ).merge(
        df_crh[mask_c], on='folio', how='inner'
    )

    # Step 2: Compute the average "Value money paid in pesos last 12 months" (crh03_2)
    # over all households meeting Condition C (crh03_1 == 1), ignoring missing values.
    # The instruction says: "computed over all households whose 'How much money has the household paid in the last 12 months' is 'Value' ... ignoring missing values"
    # It does NOT say to filter by A and B for the average calculation.
    
    # Get all households where crh03_1 == 1
    df_c_only = df_crh[df_crh['crh03_1'] == 1]
    
    # Calculate average of crh03_2, ignoring NaNs
    avg_paid = df_c_only['crh03_2'].mean()

    # Step 3: Filter the previously filtered dataset (A & B & C) where crh03_2 < avg_paid
    # We need to bring crh03_2 back into the filtered dataframe if it wasn't there, or just filter using the condition on the merged data.
    # Since we merged df_crh[mask_c], the column crh03_2 exists in df_filtered.
    
    df_final = df_filtered[df_filtered['crh03_2'] < avg_paid]

    # Step 4: Select required columns: "Household ID" (folio) and "Age Interviewed" (edad)
    result = df_final[['folio', 'edad']]

    return result