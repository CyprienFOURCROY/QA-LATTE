import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_crh, on='folio')

    # Filter the households based on the given conditions
    filtered_df = merged_df[
        (merged_df['crh02_1'] == 1) & 
        (merged_df['in01b_1'] == 1) & 
        (merged_df['crh02_2'] > 0)
    ]

    # Calculate the average age and total debt for each state
    result = filtered_df.groupby('ent').agg({
        'edad': 'mean',
        'crh02_2': 'sum'
    }).reset_index()

    # Filter states where average age is greater than 40
    result = result[result['edad'] > 40]

    # Sort by total debt in descending order and get the top 5
    result = result.sort_values(by='crh02_2', ascending=False).head(5)

    # Rename columns for clarity
    result.columns = ['state', 'average_age', 'total_debt']

    return result