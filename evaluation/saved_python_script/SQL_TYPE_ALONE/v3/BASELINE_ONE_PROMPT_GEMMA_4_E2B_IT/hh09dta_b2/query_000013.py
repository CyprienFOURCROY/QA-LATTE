import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se_enriched = tables["ii_se_enriched"]

    # Step 1: Merge the tables
    merged_df = pd.merge(df_portad, df_se_enriched, on='folio', how='inner')

    # Step 2: Apply initial filters
    # Filter 1: State is Oaxaca (ent = 20)
    # Filter 2: Last 5 years HH: lost viv/neg natural disaster is Yes (se02da_1 = 1)
    filtered_df = merged_df[
        (merged_df['ent'] == 20) & 
        (merged_df['se02da_1'] == 1)
    ].copy()

    # Step 3: Calculate the average "Age Interviewed" for this subset
    if not filtered_df.empty:
        avg_age = filtered_df['edad'].mean()
    else:
        # If no households match the criteria, return an empty DataFrame
        return pd.DataFrame({
            'folio': [],
            'edad': [],
            'se02da_1': [],
            'nna01': []
        })

    # Step 4: Filter households whose "Age Interviewed" is greater than the average
    result_df = filtered_df[filtered_df['edad'] > avg_age]

    # Step 5: Select the required output columns
    final_output = result_df[[
        'folio', 
        'edad', 
        'se02da_1', 
        'nna01'
    ]].reset_index(drop=True)

    return final_output