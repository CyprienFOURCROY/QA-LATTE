import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    # 1. Identify households where "Feel safe at home?" (vlh04) is "Unsafe" (3) or "Very unsafe" (4).
    unsafe_households = df_vlh[df_vlh['vlh04'].isin([3, 4])].copy()

    # 2. Calculate the average "Last 12 months money value in pesos owed credit/loans" (crh02_2)
    # for this subset, ignoring missing values.
    avg_debt_unsafe = unsafe_households['crh02_2'].mean()

    # Handle case where average might be NaN if no unsafe households exist (though unlikely given N_ROWS)
    if pd.isna(avg_debt_unsafe):
        return pd.DataFrame({
            "Household ID": [],
            "Last 12 months money value in pesos owed credit/loans": [],
            "Feel safe at home?": []
        })

    # 3. Filter the main dataset (ii_crh) for households whose debt value is greater than the calculated average.
    result_df = df_crh[df_crh['crh02_2'] > avg_debt_unsafe].copy()

    # 4. Select the required columns: Household ID (folio), debt value (crh02_2), and safety status (vlh04).
    # We need to join with df_vlh to get vlh04.
    
    # Merge df_crh and df_vlh on 'folio'
    merged_df = pd.merge(result_df[['folio', 'crh02_2']], 
                          df_vlh[['folio', 'vlh04']], 
                          on='folio', 
                          how='inner')

    # Select final required columns
    final_result = merged_df[['folio', 'crh02_2', 'vlh04']].rename(columns={
        'folio': 'Household ID',
        'crh02_2': 'Last 12 months money value in pesos owed credit/loans',
        'vlh04': 'Feel safe at home?'
    })

    return final_result