import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_nna, on='folio')

    # Filter the households whose "HHM owns/shares non-ag business" is "Yes"
    filtered_df = merged_df[merged_df['nna01'] == 1.0]

    # Group by 'ent' and calculate the total "Amount received directly Other Government Program" and the number of households
    grouped_df = filtered_df.groupby('ent').agg({'in02a10': lambda x: x.fillna(0).sum(), 'folio': 'count'})

    # Filter the groups whose total "Amount received directly Other Government Program" is at least 10000
    filtered_grouped_df = grouped_df[grouped_df['in02a10'] >= 10000]

    # Sort the groups by the total "Amount received directly Other Government Program" in descending order
    sorted_grouped_df = filtered_grouped_df.sort_values(by='in02a10', ascending=False)

    # Reset the index to include 'ent' in the dataframe
    result_df = sorted_grouped_df.reset_index()

    # Rename the columns
    result_df = result_df.rename(columns={'ent': 'State', 'in02a10': 'Total Amount', 'folio': 'Number of Households'})

    return result_df