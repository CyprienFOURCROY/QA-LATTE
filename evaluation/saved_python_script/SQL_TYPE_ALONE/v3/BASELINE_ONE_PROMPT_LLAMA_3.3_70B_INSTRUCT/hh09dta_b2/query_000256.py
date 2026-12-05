import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_vlh, on='folio')

    # Filter the merged dataframe for households where the answer to "Do you know family/friend who has been robbed house/business in the last 5 years?" is "Yes"
    filtered_df = merged_df[merged_df['vlh08a'] == 1.0]

    # Group the filtered dataframe by 'ent' (State) and calculate the average 'edad' (Age Interviewed) and count of households
    grouped_df = filtered_df.groupby('ent').agg({'edad': ['mean', 'count']})

    # Rename the columns
    grouped_df.columns = ['average_age', 'count']

    # Filter the grouped dataframe for states where the average age is greater than 40
    filtered_grouped_df = grouped_df[grouped_df['average_age'] > 40]

    # Sort the filtered grouped dataframe by count in descending order and select the top 5 states
    top_5_states = filtered_grouped_df.sort_values(by='count', ascending=False).head(5)

    # Reset the index to get the state values
    top_5_states = top_5_states.reset_index()

    # Rename the columns
    top_5_states = top_5_states.rename(columns={'ent': 'state', 'count': 'household_count', 'average_age': 'average_age_interviewed'})

    return top_5_states