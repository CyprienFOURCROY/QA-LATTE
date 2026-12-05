import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_in, on='folio')

    # Filter the dataframe to include only rows where 'edad' is greater than 50
    filtered_df = merged_df[merged_df['edad'] > 50]

    # Replace missing values in 'in02a10' with 0
    filtered_df['in02a10'] = filtered_df['in02a10'].fillna(0)

    # Calculate the total 'Amount received directly Other Government Program'
    total_amount = filtered_df['in02a10'].sum()

    # Return the result as a pandas DataFrame
    return pd.DataFrame({"total_amount": [total_amount]})