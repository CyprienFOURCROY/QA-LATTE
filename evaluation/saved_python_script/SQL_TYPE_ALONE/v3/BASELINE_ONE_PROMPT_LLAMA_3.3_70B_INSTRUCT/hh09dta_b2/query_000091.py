import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Filter households with "Amount received directly Other Government Program" greater than 0
    filtered_df_in = df_in[df_in['in02a10'] > 0]

    # Merge filtered df_in with df_ah and df_portad
    merged_df = pd.merge(filtered_df_in, df_ah, on='folio')
    merged_df = pd.merge(merged_df, df_portad, on='folio')

    # Filter households with "Value living house" greater than or equal to 50000
    filtered_merged_df = merged_df[merged_df['ah04a_2'] >= 50000]

    # Group by "State" and calculate average "Value living house"
    grouped_df = filtered_merged_df.groupby('ent')['ah04a_2'].agg(['mean', 'count']).reset_index()

    # Filter top 5 states with highest average "Value living house"
    top_5_states = grouped_df.nlargest(5, 'mean')

    return top_5_states