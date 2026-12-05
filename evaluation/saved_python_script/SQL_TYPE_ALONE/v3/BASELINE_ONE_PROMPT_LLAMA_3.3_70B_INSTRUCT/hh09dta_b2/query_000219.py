import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_in, on='folio')

    # Replace missing values in 'in02a10' with 0
    merged_df['in02a10'] = merged_df['in02a10'].fillna(0)

    # Group by 'ent' and calculate the average of 'in02a10'
    avg_in02a10 = merged_df.groupby('ent')['in02a10'].mean().reset_index()

    # Sort the dataframe by 'in02a10' in descending order and select the top 5
    top_5_states = avg_in02a10.sort_values(by='in02a10', ascending=False).head(5)

    # Merge the top 5 states with the original dataframe to get the count of households
    top_5_states = pd.merge(top_5_states, merged_df[['ent', 'folio']].drop_duplicates(), on='ent', how='left')

    # Group by 'ent' and count the number of households
    household_count = merged_df['folio'].value_counts().reset_index()
    household_count.columns = ['ent', 'count']

    # Merge the top 5 states with the household count
    top_5_states = pd.merge(top_5_states, household_count, on='ent', how='left')

    # Rename the columns
    top_5_states.columns = ['State', 'Average Amount', 'Household ID', 'Number of Households']

    # Drop the 'Household ID' column
    top_5_states = top_5_states.drop('Household ID', axis=1)

    return top_5_states