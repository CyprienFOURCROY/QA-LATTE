import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # 1. Filter households where "Last 12 months received Liconsa Milk?" (in03a) is "Yes" (1)
    df_liconsa_yes = df_in[df_in['in03a'] == 1].copy()

    # 2. Merge with ii_ah to get electronic device values
    df_merged = pd.merge(df_liconsa_yes, df_ah, on='folio', how='left')

    # 3. Calculate the total "Value electronic device" for each household
    # Missing values (NaN) are treated as 0 for summation, as per instructions.
    df_merged['ah04e_2'] = df_merged['ah04e_2'].fillna(0)
    
    total_value = df_merged.groupby('folio')['ah04e_2'].sum().reset_index()
    total_value.rename(columns={'ah04e_2': 'total_electronic_device_value'}, inplace=True)

    # 4. Find the top 10 households based on the total value
    top_10_households = total_value.sort_values(by='total_electronic_device_value', ascending=False).head(10)['folio']

    # 5. Retrieve all recorded information for these top 10 households
    result_df = pd.merge(df_merged, top_10_households, on='folio', how='inner')
    
    # Select all columns from the merged result
    return result_df