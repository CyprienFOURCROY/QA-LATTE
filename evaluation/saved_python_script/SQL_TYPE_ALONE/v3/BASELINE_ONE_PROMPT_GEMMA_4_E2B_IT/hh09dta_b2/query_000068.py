import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # --- Step 1: Calculate the required average (Avg_Credit_Debt) ---

    # 1.1 Filter ii_crh for households where 'Last 12 months money owed credit/loans' (crh02_1) is "Value" (1.0)
    df_crh_filtered_1 = df_crh[df_crh['crh02_1'] == 1.0].copy()

    # 1.2 Join with ii_in and filter based on criteria:
    #    - 'Amount received directly Other Government Program' (in02a10) > 0
    #    - 'Which type of institution HHM have savings' (crh01_1d) is "Do not have savings" (1.0)
    df_s2 = pd.merge(
        df_crh_filtered_1,
        df_in,
        on='folio',
        how='inner'
    )
    df_s2 = df_s2[df_s2['in02a10'] > 0]
    df_s2 = df_s2[df_s2['crh01_1d'] == 1.0]

    # 1.3 Calculate the average of 'Last 12 months money value in pesos owed credit/loans' (crh02_2)
    avg_credit_debt = df_s2['crh02_2'].mean()

    # --- Step 2 & 3: Identify target households and count interviewed persons ---

    # Define criteria for the final set of households (H1)
    # 1. crh02_1 == 1.0 (Value)
    # 2. crh01_1d == 1.0 (Do not have savings)
    # 3. in02a10 > 0
    # 4. crh02_2 > avg_credit_debt
    # 5. edad > 18

    # Filter df_crh for H1 criteria
    df_crh_h1 = df_crh[
        (df_crh['crh02_1'] == 1.0) &
        (df_crh['crh01_1d'] == 1.0)
    ].copy()

    # Merge with ii_in to check in02a10
    df_h1_temp = pd.merge(
        df_crh_h1,
        df_in,
        on='folio',
        how='inner'
    )

    # Apply remaining criteria for H1
    df_h1 = df_h1_temp[
        (df_h1_temp['in02a10'] > 0) &
        (df_h1_temp['crh02_2'] > avg_credit_debt)
    ].copy()

    # Filter ii_portad for H1 households (Age Interviewed > 18)
    df_h1_portad = pd.merge(
        df_h1,
        df_portad,
        on='folio',
        how='inner'
    )
    df_h1_portad = df_h1_portad[df_h1_portad['edad'] > 18]

    # Result A: Total number of these households
    count_households = df_h1_portad['folio'].nunique()

    # Identify the set of target households (H1_folios)
    h1_folios = set(df_h1_portad['folio'])

    # Calculate Result B: Total number of interviewed persons satisfying H2 criteria
    # H2 criteria:
    # 1. in02a10 > 0
    # 2. crh02_1 == 1.0
    # 3. crh01_1d == 1.0
    # 4. crh02_2 > avg_credit_debt
    # 5. edad > 18

    # Filter df_portad for all rows matching H2 criteria
    df_h2_portad = pd.merge(
        df_portad,
        df_in,
        on='folio',
        how='inner'
    )
    df_h2_portad = pd.merge(
        df_h2_portad,
        df_crh,
        on='folio',
        how='inner'
    )

    df_h2 = df_h2_portad[
        (df_h2_portad['in02a10'] > 0) &
        (df_h2_portad['crh02_1'] == 1.0) &
        (df_h2_portad['crh01_1d'] == 1.0) &
        (df_h2_portad['crh02_2'] > avg_credit_debt) &
        (df_h2_portad['edad'] > 18)
    ]

    count_persons = len(df_h2)

    return pd.DataFrame(
        {
            "total_households": [count_households],
            "total_interviewed_persons": [count_persons]
        }
    )