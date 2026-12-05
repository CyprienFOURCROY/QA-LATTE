import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_crh, on='folio')

    # Filter the merged dataframe for households that have paid a value in the last 12 months
    filtered_df = merged_df[merged_df['crh03_1'] == 1]

    # Replace missing values in 'crh03_2' with 0
    filtered_df['crh03_2'] = filtered_df['crh03_2'].fillna(0)

    # Group the filtered dataframe by 'ent' and calculate the total 'crh03_2' and count of households
    grouped_df = filtered_df.groupby('ent').agg({'crh03_2': ['sum', 'count']})

    # Reset the index to include 'ent' as a column
    grouped_df = grouped_df.reset_index()

    # Rename the columns
    grouped_df.columns = ['ent', 'total_crh03_2', 'count']

    # Filter the grouped dataframe for households with a total 'crh03_2' of at least 50000
    filtered_grouped_df = grouped_df[grouped_df['total_crh03_2'] >= 50000]

    # Sort the filtered grouped dataframe by 'total_crh03_2' in descending order and select the top 5
    top_5_df = filtered_grouped_df.sort_values(by='total_crh03_2', ascending=False).head(5)

    return top_5_df