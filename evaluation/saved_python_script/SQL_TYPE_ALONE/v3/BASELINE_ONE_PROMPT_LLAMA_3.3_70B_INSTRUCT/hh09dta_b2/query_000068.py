import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_crh, on='folio')

    # Filter the dataframe based on the conditions
    filtered_df = merged_df[
        (merged_df['in02a10'] > 0) &
        (merged_df['crh02_1'] == 1) &
        (merged_df['crh01_1a'] == 1) &
        (merged_df['edad'] > 18)
    ]

    # Calculate the average 'Last 12 months money value in pesos owed credit/loans'
    avg_crh02_2 = merged_df[merged_df['crh02_1'] == 1]['crh02_2'].mean()

    # Filter the dataframe based on the average 'Last 12 months money value in pesos owed credit/loans'
    filtered_df = filtered_df[filtered_df['crh02_2'] > avg_crh02_2]

    # Count the number of households and the total number of interviewed persons
    total_households = len(filtered_df['folio'].unique())
    total_interviewed_persons = len(filtered_df)

    # Return the results as a pandas DataFrame
    return pd.DataFrame({
        'total_households': [total_households],
        'total_interviewed_persons': [total_interviewed_persons]
    })