import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # 1. Merge the two tables on 'folio'
    df_merged = pd.merge(df_portad, df_vlh, on='folio', how='inner')

    # 2. Filter households where "Number of times robbed in HH" (vlh18) is greater than 0
    df_robbed = df_merged[df_merged['vlh18'] > 0]

    # 3. Group by State ('ent') and calculate the average 'Age Interviewed' ('edad')
    avg_age_by_state = df_robbed.groupby('ent')['edad'].mean().reset_index()

    # 4. Sort the results by average age in descending order and select the top 5
    top_5_states = avg_age_by_state.sort_values(by='edad', ascending=False).head(5)

    # 5. Format the output
    return top_5_states