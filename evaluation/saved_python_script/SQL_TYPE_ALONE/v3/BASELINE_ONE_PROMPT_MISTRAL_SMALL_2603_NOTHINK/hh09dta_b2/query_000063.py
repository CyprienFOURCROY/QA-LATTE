import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]

    # Filter households in Jalisco with age > 30
    jalisco_30plus = df_portad[(df_portad['ent'] == 14.0) & (df_portad['edad'] > 30.0)]

    # Merge with vlh to get robbery data
    merged = jalisco_30plus.merge(df_vlh, on='folio', how='inner')

    # Calculate average robbery count since 2005 for these households
    avg_robbery = merged['vlh18a'].mean(skipna=True)

    # Filter households with robbery count > average
    target_households = merged[merged['vlh18a'] > avg_robbery]

    # Calculate average age
    avg_age = target_households['edad'].mean(skipna=True)

    # Calculate average amount received from Other Government Program
    # Merge with ii_in to get the amount
    final_merged = target_households.merge(df_in, on='folio', how='inner')
    avg_amount = final_merged['in02a10'].mean(skipna=True)

    return pd.DataFrame({
        "average_age": [avg_age],
        "average_amount_other_gov_program": [avg_amount]
    })