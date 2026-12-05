import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Merge the tables on 'folio'
    merged_df = pd.merge(df_portad, df_in, on='folio', how='inner')

    # Filter households where "Age Interviewed" (edad) is greater than 60
    filtered_df = merged_df[merged_df['edad'] > 60].copy()

    # Calculate the total "Amount received directly Other Government Program" (in02a10).
    # Missing values (NaN) count as 0.
    # Since the question asks for the average across households for each state,
    # we calculate the mean of in02a10 grouped by ent.
    
    # Fill NaN values in 'in02a10' with 0
    filtered_df['in02a10'] = filtered_df['in02a10'].fillna(0)

    # Group by 'ent' (State) and calculate the mean of 'in02a10'
    result = filtered_df.groupby('ent')['in02a10'].mean().reset_index()
    
    return result