import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_se = tables["ii_se"]

    # 1. Filter households where "Age Interviewed" (edad) is greater than 40
    df_portad_filtered = df_portad[df_portad['edad'] > 40]

    # 2. Filter households where "Feel safe at home?" (vlh04) is "Unsafe" (value 3)
    df_se_filtered = df_se[df_se['vlh04'] == 3]

    # 3. Filter households where "Amount received directly Other Government Program" (in02a10) is greater than 0
    df_in_filtered = df_in[df_in['in02a10'] > 0]

    # Join the filtered dataframes on 'folio'
    merged_df = pd.merge(
        df_portad_filtered,
        df_se_filtered,
        on='folio',
        how='inner'
    )
    merged_df = pd.merge(
        merged_df,
        df_in_filtered,
        on='folio',
        how='inner'
    )

    # Calculate the average of "Amount received directly Other Government Program" (in02a10)
    average_amount = merged_df['in02a10'].mean()

    return pd.DataFrame({"average_amount_received_other_government_program": [average_amount]})