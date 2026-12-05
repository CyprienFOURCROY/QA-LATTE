import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]

    # 1. Filter ii_portad for State "Oaxaca" (ent = 20)
    df_portad_filtered = df_portad[df_portad['ent'] == 20].copy()

    # 2. Filter ii_in for "Amount received directly Other Government Program" > 0 (in02a10 > 0)
    df_in_filtered = df_in[df_in['in02a10'] > 0].copy()

    # 3. Filter ii_se for "Last 5 years HH: unemployment/failure com HHM" is "Yes" (se02ca_2 = 1)
    df_se_filtered = df_se[df_se['se02ca_2'] == 1].copy()

    # 4. Filter ii_ah for "Value electronic device?" is "Yes" (ah04e_2 = 1)
    df_ah_filtered = df_ah[df_ah['ah04e_2'] == 1].copy()

    # 5. Merge the filtered dataframes
    merged_df = df_portad_filtered
    merged_df = pd.merge(merged_df, df_in_filtered, on='folio', how='inner')
    merged_df = pd.merge(merged_df, df_se_filtered, on='folio', how='inner')
    merged_df = pd.merge(merged_df, df_ah_filtered, on='folio', how='inner')

    # 6. Calculate the required metrics
    
    # Count of households
    household_count = merged_df.shape[0]
    
    # Average of "Value electronic device" (ah04e_2), ignoring missing values
    average_electronic_device = merged_df['ah04e_2'].mean()

    return pd.DataFrame(
        {
            "average_value_electronic_device": [average_electronic_device],
            "total_households": [household_count]
        }
    )