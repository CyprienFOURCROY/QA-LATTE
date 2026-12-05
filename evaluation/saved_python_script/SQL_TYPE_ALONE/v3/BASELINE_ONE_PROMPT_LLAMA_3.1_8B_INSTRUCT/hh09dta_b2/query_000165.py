import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "Last 12 months received Other Government Help?" is "Yes" 
    # and whose "Last 5 years HH: unemployment/failure com HHM" is "Yes"
    filtered_df = df_in[(df_in['in03c_1'] == 1) & (df_in['se01c'] == 1)]

    # Merge the filtered households with the ii_portad table
    merged_df = pd.merge(filtered_df, df_portad, on='folio')

    # Group the merged DataFrame by "State" and calculate the average "Age Interviewed"
    grouped_df = merged_df.groupby('ent')['edad'].mean().reset_index()

    # Sort the grouped DataFrame by the average "Age Interviewed" in descending order
    sorted_df = grouped_df.sort_values(by='edad', ascending=False)

    # Select the top 10 values of "State" with the highest average "Age Interviewed"
    top_10_df = sorted_df.head(10)

    return top_10_df