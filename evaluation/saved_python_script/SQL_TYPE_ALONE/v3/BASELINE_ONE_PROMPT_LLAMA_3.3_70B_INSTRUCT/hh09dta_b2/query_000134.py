import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_in, df_portad, on='folio', how='inner')

    # Filter the merged dataframe where 'Last 12 months money owed credit/loans' is 'Value'
    filtered_df = merged_df[merged_df['in01b_1'] == 1]

    # Replace missing values with 0 in 'Last 12 months money value in pesos owed credit/loans'
    filtered_df['in01b_2'] = filtered_df['in01b_2'].fillna(0)

    # Group by 'State' and find the maximum 'Last 12 months money value in pesos owed credit/loans'
    max_values = filtered_df.groupby('ent')['in01b_2'].max().reset_index()

    # Sort the max_values dataframe in descending order and select the top 5
    top_5_max_values = max_values.sort_values(by='in01b_2', ascending=False).head(5)

    return top_5_max_values