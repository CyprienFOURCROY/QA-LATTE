import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_vlh, on='folio')

    # Filter the merged dataframe for households where the answer to "Feel safe at home?" is "Unsafe"
    unsafe_df = merged_df[merged_df['vlh04'] == 3]

    # Group the unsafe dataframe by 'ent' and count the number of households for each state
    state_counts = unsafe_df['ent'].value_counts()

    # Filter the state counts for states with more than 5 households
    filtered_counts = state_counts[state_counts > 5]

    # Sort the filtered counts in descending order
    sorted_counts = filtered_counts.sort_values(ascending=False)

    # Create a dataframe from the sorted counts
    result_df = pd.DataFrame({'State': sorted_counts.index, 'Count': sorted_counts.values})

    return result_df