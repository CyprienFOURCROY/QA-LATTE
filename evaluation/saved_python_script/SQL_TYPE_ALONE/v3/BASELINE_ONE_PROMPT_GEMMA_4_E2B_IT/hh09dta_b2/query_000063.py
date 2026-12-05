import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]

    # 1. Identify households in Jalisco (ent=14) and Age > 30
    jalisco_age_filter = (df_portad['ent'] == 14) & (df_portad['edad'] > 30)
    df_jalisco_age = df_portad[jalisco_age_filter].copy()

    # 2. Merge with ii_vlh to get vlh18a
    df_merged = pd.merge(df_jalisco_age, df_vlh[['folio', 'vlh18a']], on='folio', how='inner')

    # 3. Calculate the average vlh18a for this group (ignoring missing values)
    avg_vlh18a = df_merged['vlh18a'].mean()

    # 4. Filter the merged data where vlh18a is greater than the calculated average
    df_final = df_merged[df_merged['vlh18a'] > avg_vlh18a].copy()

    # 5. Calculate the required averages for the final filtered group (ignoring missing values)
    avg_edad = df_final['edad'].mean()
    avg_in02a10 = df_final['in02a10'].mean()

    return pd.DataFrame(
        {"average_age": [avg_edad], "average_other_gov_program": [avg_in02a10]}
    )