import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]

    # Step 1: Join ii_portad and ii_vlh on 'folio'
    df_merged = pd.merge(df_portad, df_vlh, on='folio', how='inner')

    # Step 2: Join the result with ii_ah on 'folio' and 'ls'
    df_final = pd.merge(df_merged, df_ah, on=['folio', 'ls'], how='inner')

    # Step 3: Apply initial filters
    # Filter 1: State is Oaxaca (ent = 20)
    # Filter 2: Feel safe at home? is Unsafe (3) or Very unsafe (4) (vlh04 in [3, 4])
    # Filter 3: HHM owns living house? is Yes (ah03a = 1)
    
    filtered_df = df_final[
        (df_final['ent'] == 20) &
        (df_final['vlh04'].isin([3, 4])) &
        (df_final['ah03a'] == 1)
    ].copy()

    # Step 4: Calculate the average "Value living house" (ah04a_2)
    avg_value_living_house = filtered_df['ah04a_2'].mean()

    # Step 5: Filter based on the average
    result_df = filtered_df[filtered_df['ah04a_2'] > avg_value_living_house]

    # Step 6: Select required columns
    output_df = result_df[['folio', 'ls', 'ah04a_2']]

    return output_df