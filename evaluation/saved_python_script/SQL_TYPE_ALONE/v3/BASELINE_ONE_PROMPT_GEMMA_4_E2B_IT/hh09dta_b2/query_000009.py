import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # 1. Join the tables on 'folio'
    merged_df = pd.merge(df_portad, df_nna, on='folio', how='inner')

    # 2. Filter for households where State is "Oaxaca" (ent=20) and HHM owns/shares non-ag business is "Yes" (nna01=1)
    filtered_df = merged_df[
        (merged_df['ent'] == 20) & 
        (merged_df['nna01'] == 1)
    ]

    # 3. Group by State ('ent') and calculate the average 'edad' (Age Interviewed)
    average_ages = filtered_df.groupby('ent')['edad'].mean().reset_index()
    average_ages.rename(columns={'edad': 'average_age'}, inplace=True)

    # 4. Sort the results from highest to lowest average "Age Interviewed"
    result_df = average_ages.sort_values(by='average_age', ascending=False)

    return result_df