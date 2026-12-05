import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_in, on='folio')

    # Filter the merged dataframe for households with "Amount received directly Other Government Program" greater than 0
    filtered_df = merged_df[merged_df['in02a10'] > 0]

    # Group the filtered dataframe by 'ent' (State) and calculate the average 'edad' (Age Interviewed)
    avg_age_df = filtered_df.groupby('ent')['edad'].mean().reset_index()

    # Filter the average age dataframe for states with average age greater than 35
    filtered_avg_age_df = avg_age_df[avg_age_df['edad'] > 35]

    # Sort the filtered average age dataframe in descending order by average age and select the top 5 states
    top_5_states_df = filtered_avg_age_df.sort_values(by='edad', ascending=False).head(5)

    # Merge the top 5 states dataframe with the filtered dataframe to get the count of households for each state
    result_df = pd.merge(top_5_states_df, filtered_df, on='ent')
    result_df = result_df.groupby('ent')['edad'].agg(['mean', 'count']).reset_index()

    return result_df