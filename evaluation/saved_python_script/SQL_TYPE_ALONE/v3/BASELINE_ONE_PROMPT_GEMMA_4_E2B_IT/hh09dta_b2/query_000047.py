import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # 1. Filter households where State ('ent') is 'Oaxaca' (20)
    oaxaca_portad = df_portad[df_portad['ent'] == 20].copy()

    # 2. Merge with ii_vlh to get vlh18 (Total times entered rob house/business/parcel) and vlh4 (Feel safe at home?)
    merged_df = pd.merge(
        oaxaca_portad,
        df_vlh[['folio', 'vlh18', 'vlh4']],
        on='folio',
        how='inner'
    )

    # 3. Calculate the average vlh18 for this group, ignoring missing values
    avg_vlh18 = merged_df['vlh18'].mean()

    # 4. Filter households whose vlh18 is greater than the calculated average
    result_df = merged_df[merged_df['vlh18'] > avg_vlh18]

    # 5. Select the required columns
    output_columns = [
        'folio',
        'ent',
        'edad',
        'vlh18',
        'vlh4'
    ]

    return result_df[output_columns]