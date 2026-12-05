import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]

    # Filter households where "Feel safe at home?" is "Very safe" or "Safe" (1 or 2)
    safe_households = df_vlh[df_vlh['vlh04'].isin([1.0, 2.0])]

    # Filter households where "Last 12 months money owed credit/loans" is "Value" (1.0)
    credit_households = df_crh[df_crh['crh02_1'] == 1.0]

    # Merge safe households with credit households on folio
    merged = pd.merge(safe_households, credit_households, on='folio', how='inner')

    # Merge with portad to get state and age
    final_merged = pd.merge(merged, df_portad, on='folio', how='inner')

    # Group by state and calculate average age and count households
    result = final_merged.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        num_households=('folio', 'count')
    ).reset_index()

    # Sort by avg_age descending
    result = result.sort_values('avg_age', ascending=False)

    return result