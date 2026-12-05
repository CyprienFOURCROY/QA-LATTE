import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value" and 
    # for which the answer to "Feel safe at home?" is not "Very safe"
    filtered_df = df_in[(df_in['crh02_1'] == 1) & ((df_in['vlh04'].isin([1, 2, 3, 4])) | (df_in['vlh04'].isnull()))]

    # Merge with ii_portad to get "Age Interviewed"
    merged_df = pd.merge(filtered_df, df_portad, on='folio')

    # Group by "State" and "Feel safe at home?" and calculate average total "Last 12 months money value in pesos owed credit/loans" 
    # (missing values count as 0), average "Age Interviewed", and number of households
    grouped_df = merged_df.groupby(['ent', 'vlh04']).agg({
        'crh02_2': 'mean',
        'edad': 'mean',
        'folio': 'count'
    }).reset_index()

    # Rename columns
    grouped_df.columns = ['state', 'feel_safe_at_home', 'average_total_money_owed', 'average_age', 'number_of_households']

    # Sort by average total money owed in descending order and select top 10 combinations
    sorted_df = grouped_df.sort_values(by='average_total_money_owed', ascending=False).head(10)

    return sorted_df