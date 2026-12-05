import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah_enriched = tables["ii_ah_enriched"]
    df_crh_enriched = tables["ii_crh_enriched"]

    # Step 1: Join ii_portad with ii_ah_enriched on folio and ls
    df_merged = pd.merge(
        df_portad,
        df_ah_enriched,
        on=['folio', 'ls'],
        how='inner'
    )

    # Step 2: Join the result with ii_crh_enriched on folio and ls
    df_final = pd.merge(
        df_merged,
        df_crh_enriched,
        on=['folio', 'ls'],
        how='inner'
    )

    # Step 3: Apply filtering conditions
    # Condition 1: State is "Oaxaca" (ent = 20)
    # Condition 2: HHM owns living house? is "Yes" (ah03a = 1)
    # Condition 3: Last 12 months money owed credit/loans is "Did not incur debts in the last 12 months" (crh02_1 = 2)
    
    filtered_df = df_final[
        (df_final['ent'] == 20) &
        (df_final['ah03a'] == 1) &
        (df_final['crh02_1'] == 2)
    ]

    # Step 4: Calculate the average "Age Interviewed" (edad)
    average_age = filtered_df['edad'].mean()

    return pd.DataFrame(
        {"average_age": [average_age]}
    )