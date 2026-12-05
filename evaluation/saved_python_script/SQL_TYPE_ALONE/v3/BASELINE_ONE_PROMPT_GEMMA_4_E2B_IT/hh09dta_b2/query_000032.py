import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Step 1: Merge ii_portad and ii_su
    df_merged = pd.merge(df_portad, df_su, on='folio', how='inner')

    # Step 2: Merge the result with ii_crh
    df_final = pd.merge(df_merged, df_crh, on='folio', how='inner')

    # Step 3: Apply initial filters
    # State is "Oaxaca" (ent = 20)
    # HHM use a plot/land for showing/farming/vegetable is "Yes" (su01 = 1)
    # Which type of institution HHM have savings is "Bank" (crh01_1b = 2)
    
    filtered_df = df_final[
        (df_final['ent'] == 20) &
        (df_final['su01'] == 1) &
        (df_final['crh01_1b'] == 2)
    ].copy()

    # Step 4: Calculate the average "Age Interviewed" (edad) for this filtered subset
    avg_age = filtered_df['edad'].mean()

    # Step 5: Filter based on age comparison
    result_df = filtered_df[filtered_df['edad'] > avg_age]

    # Step 6: Select and rename columns for final output
    output_df = result_df[[
        'folio', 
        'edad', 
        'ent', 
        'su01', 
        'crh01_1b'
    ]].rename(columns={
        'folio': 'Household ID',
        'edad': 'Age Interviewed',
        'ent': 'State',
        'su01': 'HHM use a plot/land for showing/farming/vegetable',
        'crh01_1b': 'Which type of institution HHM have savings: Bank'
    })

    return output_df