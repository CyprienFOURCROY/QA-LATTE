import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_vlh, on='folio')

    # Filter the merged dataframe for households where the answer to "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_df = merged_df[(merged_df['vlh04'] == 3) | (merged_df['vlh04'] == 4)]

    # Group the unsafe dataframe by 'ent' and count the number of households
    ent_counts = unsafe_df['ent'].value_counts()

    # Get the top 5 'ent' values with the highest counts
    top_5_ent = ent_counts.nlargest(5)

    # Initialize lists to store the results
    ent_values = []
    counts = []
    max_vlh18a = []

    # Iterate over the top 5 'ent' values
    for ent in top_5_ent.index:
        # Filter the unsafe dataframe for the current 'ent' value
        ent_df = unsafe_df[unsafe_df['ent'] == ent]

        # Append the 'ent' value and its count to the lists
        ent_values.append(ent)
        counts.append(len(ent_df))

        # Calculate the maximum 'Total times entered rob house/business/parcel' for the current 'ent' value
        max_vlh18 = ent_df['vlh18a'].max()
        if np.isnan(max_vlh18):
            max_vlh18a.append(np.nan)
        else:
            max_vlh18a.append(max_vlh18)

    # Create a dataframe with the results
    result_df = pd.DataFrame({
        'State': ent_values,
        'Count': counts,
        'Max Total Times Entered': max_vlh18a
    })

    return result_df