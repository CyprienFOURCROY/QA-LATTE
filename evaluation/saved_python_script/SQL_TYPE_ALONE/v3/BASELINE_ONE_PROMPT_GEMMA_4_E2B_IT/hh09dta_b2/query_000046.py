import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]

    # Step 1: Filter ii_vlh for "Unsafe" (3) or "Very unsafe" (4)
    df_vlh_filtered = df_vlh[df_vlh['vlh04'].isin([3.0, 4.0])].copy()

    # Step 2: Filter ii_crh for "Value" (1) for 'crh02_1'
    df_crh_filtered = df_crh[df_crh['crh02_1'].isin([1.0])].copy()

    # Step 3: Merge the filtered datasets on 'folio'
    merged_df = pd.merge(
        df_portad,
        df_vlh_filtered,
        on='folio',
        how='inner'
    )
    merged_df = pd.merge(
        merged_df,
        df_crh_filtered,
        on='folio',
        how='inner'
    )

    # Step 4: Group by 'ent' (State) and calculate the average 'edad' (Age Interviewed)
    average_age_by_state = merged_df.groupby('ent')['edad'].mean().reset_index()

    # Step 5: Sort and select the top 10
    result = average_age_by_state.sort_values(by='edad', ascending=False).head(10)

    return result