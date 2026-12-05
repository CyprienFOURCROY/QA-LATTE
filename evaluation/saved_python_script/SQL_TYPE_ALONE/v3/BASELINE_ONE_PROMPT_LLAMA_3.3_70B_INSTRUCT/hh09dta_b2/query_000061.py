import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge the two dataframes on 'folio' and 'ls'
    merged_df = pd.merge(df_portad, df_ah, on=['folio', 'ls'])

    # Filter the merged dataframe for households where the answer to "Value electronic device?" is "Yes"
    filtered_df = merged_df[merged_df['ah04e_1'] == 1]

    # Group the filtered dataframe by 'ent' (State) and calculate the average 'edad' (Age Interviewed) and count of households
    grouped_df = filtered_df.groupby('ent')[['edad']].mean().reset_index()
    grouped_df['count'] = filtered_df.groupby('ent')['edad'].count().values

    # Filter the grouped dataframe for states with at least 50 households
    filtered_grouped_df = grouped_df[grouped_df['count'] >= 50]

    # Sort the filtered grouped dataframe by average 'edad' in descending order and select the top 10 states
    top_10_states = filtered_grouped_df.sort_values(by='edad', ascending=False).head(10)

    # Rename the columns
    top_10_states = top_10_states.rename(columns={'ent': 'State', 'edad': 'Average Age Interviewed', 'count': 'Number of Households'})

    return top_10_states