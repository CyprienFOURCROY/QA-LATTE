import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Merge the three tables on 'folio'
    df = pd.merge(df_portad, df_in, on='folio')
    df = pd.merge(df, df_ah, on='folio')

    # Filter out missing values for 'Value living house'
    df = df.dropna(subset=['ah04a_2'])

    # Group by 'State' and find the maximum 'Value living house' for each group
    max_values = df.groupby('ent')['ah04a_2'].max().reset_index()

    # Sort the groups by the maximum 'Value living house' in descending order
    max_values = max_values.sort_values(by='ah04a_2', ascending=False)

    # Select the top 5 groups
    max_values = max_values.head(5)

    return max_values