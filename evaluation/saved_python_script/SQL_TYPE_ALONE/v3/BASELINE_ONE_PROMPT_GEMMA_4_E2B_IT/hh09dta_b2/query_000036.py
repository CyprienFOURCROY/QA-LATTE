import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # 1. Filter households where "Amount received directly Other Government Program" (in02a10) is greater than 0.
    df_filtered_in = df_in[df_in['in02a10'] > 0]

    # 2. Join with ii_portad to get age and state information.
    df_merged = pd.merge(df_portad, df_filtered_in, on='folio', how='inner')

    # 3. Filter for households where "Age Interviewed" (edad) is greater than 35.
    df_filtered_age = df_merged[df_merged['edad'] > 35]

    # 4. Group by State ('ent') and calculate the average 'edad' and count of households.
    state_stats = df_filtered_age.groupby('ent').agg(
        average_age=('edad', 'mean'),
        count=('folio', 'size')
    ).reset_index()

    # 5. Sort by average age in descending order and select the top 5.
    top_5_states = state_stats.sort_values(by='average_age', ascending=False).head(5)

    # Prepare the final output format
    return top_5_states