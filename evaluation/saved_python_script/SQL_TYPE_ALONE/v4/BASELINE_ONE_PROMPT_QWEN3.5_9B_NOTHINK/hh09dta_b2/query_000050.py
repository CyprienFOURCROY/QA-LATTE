import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Merge all tables on 'folio'
    merged = df_portad.merge(df_crh, on='folio', how='inner')
    merged = merged.merge(df_ah, on='folio', how='inner')

    # Filter 1: "HHM owns other house/building?" is "Yes" (ah03b == 1)
    # Filter 2: "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1)
    mask1 = (merged['ah03b'] == 1) & (merged['crh02_1'] == 1)
    filtered_df = merged[mask1].copy()

    # Calculate the average "Last 12 months money value in pesos owed credit/loans" (crh02_2)
    # Condition: "HHM owns motor car?" is "Yes" (ah03d1 == 1) AND "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1)
    # Ignore missing values (NaN)
    mask_avg = (filtered_df['ah03d1'] == 1) & (filtered_df['crh02_1'] == 1)
    avg_debt = filtered_df.loc[mask_avg, 'crh02_2'].mean()

    # Filter 3: "Last 12 months money value in pesos owed credit/loans" > average
    # Filter 4: "Value other house" > 0 (ah04b_2 > 0)
    # Note: We apply these filters to the original merged dataset but restricted by mask1 for the first two conditions
    # Actually, the logic is:
    # 1. Start with households where ah03b==1 and crh02_1==1.
    # 2. From this set, keep those where crh02_2 > avg_debt.
    # 3. From this set, keep those where ah04b_2 > 0.
    
    # Re-evaluating the average calculation scope:
    # "computed over all households for which the answer to "HHM owns motor car?" is "Yes" and whose "Last 12 months money owed credit/loans" is "Value""
    # This scope is global, not restricted to the first filter.
    
    # Recalculate avg_debt globally based on the description
    global_mask_avg = (merged['ah03d1'] == 1) & (merged['crh02_1'] == 1)
    avg_debt_global = merged.loc[global_mask_avg, 'crh02_2'].mean()

    # Apply all filters to the initial set (ah03b==1, crh02_1==1)
    final_mask = mask1 & (merged['crh02_2'] > avg_debt_global) & (merged['ah04b_2'] > 0)
    
    result_df = merged[final_mask][['folio', 'crh02_2', 'ah04b_2']]
    result_df.columns = ['Household ID', 'Last 12 months money value in pesos owed credit/loans', 'Value other house']

    return result_df