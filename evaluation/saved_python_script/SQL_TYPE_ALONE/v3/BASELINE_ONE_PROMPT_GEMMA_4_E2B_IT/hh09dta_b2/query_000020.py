import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna_enriched"]
    df_in = tables["ii_in_enriched"]

    # 1. Merge the tables
    df = pd.merge(df_nna, df_in, on='folio', how='inner')

    # 2. Prepare 'Amount received directly Other Government Program' (in02a10)
    # Missing values count as 0 for calculations
    df['in02a10'] = df['in02a10'].fillna(0)

    # 3. Calculate the average 'Amount received directly Other Government Program'
    # ignoring missing values (standard pandas mean handles this by default)
    average_in02a10 = df['in02a10'].mean()

    # 4. Filter households based on criteria:
    # a) "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # b) Amount received directly Other Government Program > average
    
    filtered_df = df[
        (df['nna01'] == 1) & 
        (df['in02a10'] > average_in02a10)
    ].copy()

    # 5. Calculate the total 'Amount received directly Other Government Program' (which is just in02a10 for this context)
    # Since we are looking for the highest total amount, we sort by in02a10 descending.
    
    # 6. Select the top 10 households
    top_10_households = filtered_df.sort_values(by='in02a10', ascending=False).head(10)

    # 7. Return all recorded information for these top 10 households
    # We select all columns from the merged dataframe for the final output.
    return top_10_households.drop(columns=['in02a10'])

run_query = run_query