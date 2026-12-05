import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_crh, on='folio')

    # Filter the merged dataframe for households with "Last 12 months money owed credit/loans" as "Value"
    filtered_df = merged_df[merged_df['crh02_1'] == 1]

    # Group the filtered dataframe by 'ent' and calculate the average "Last 12 months money value in pesos owed credit/loans"
    avg_df = filtered_df.groupby('ent')['crh02_2'].mean().reset_index()

    # Filter the average dataframe for states with average "Last 12 months money value in pesos owed credit/loans" at least 2000
    filtered_avg_df = avg_df[avg_df['crh02_2'] >= 2000]

    # Sort the filtered average dataframe in descending order by average "Last 12 months money value in pesos owed credit/loans"
    sorted_avg_df = filtered_avg_df.sort_values(by='crh02_2', ascending=False)

    # Select the top 5 states with the highest average "Last 12 months money value in pesos owed credit/loans"
    top_5_states = sorted_avg_df.head(5)

    # Merge the top 5 states with the filtered dataframe to get the count of households for each state
    result_df = pd.merge(top_5_states, filtered_df.groupby('ent').size().reset_index(name='count'), on='ent')

    # Select the required columns
    result_df = result_df[['ent', 'crh02_2', 'count']]

    return result_df