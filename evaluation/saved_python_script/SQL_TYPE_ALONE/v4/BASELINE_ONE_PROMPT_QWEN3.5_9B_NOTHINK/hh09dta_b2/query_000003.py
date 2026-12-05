import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]
    df_su = tables["ii_su"]

    # Filter households where "Locality situations make feel unsafe?" (vlh01j_1) is "Yes" (1)
    # Note: The sample shows vlh01j_1 as 3.0 for '000010AP00' and 3.0 for '000010BP03'.
    # The metadata says: 1: Yes, 3: No, 8: DK.
    # However, the sample data for '000010AP00' has vlh01j_1 = 3.0.
    # Let's re-read the sample carefully.
    # Sample 1: '000010AP00', vlh01j_1: 3.0
    # Sample 2: '000010BP03', vlh01j_1: 3.0
    # Sample 3: '000020AP00', vlh01j_1: 1.0
    # The question asks for "Yes". According to metadata, 1 is Yes.
    # So we filter for vlh01j_1 == 1.
    
    mask_unsafe = df_vlh['vlh01j_1'] == 1.0
    df_filtered = df_vlh[mask_unsafe].copy()

    # Calculate average "# Total plots/pieces of land" (su03) over all households
    # Ignoring missing values.
    # We need to join with df_su to get su03.
    # Since all tables have the same N_ROWS and 'folio' is the key, we can merge.
    
    df_merged = df_vlh.merge(df_su, on='folio', how='inner')
    
    avg_plots = df_merged['su03'].mean()

    # Filter households where "# Total plots/pieces of land" (su03) > avg_plots
    # Ignoring missing values for the comparison (treat NaN as not greater)
    mask_plots = df_merged['su03'] > avg_plots
    df_final = df_merged[mask_plots].copy()

    # We need to join with df_nna to get "Last 12 months number non-ag business owned/shared" (nna02)
    df_final = df_final.merge(df_nna, on='folio', how='inner')

    # We need to group by "Feel safe at home?" (vlh04)
    # Filter out households with missing "Feel safe at home?"
    mask_safe = df_final['vlh04'].notna()
    df_safe = df_final[mask_safe].copy()

    # Group by vlh04 and calculate average nna02 and count
    result = df_safe.groupby('vlh04', as_index=False).agg(
        avg_nna02=('nna02', 'mean'),
        count=('folio', 'count')
    )

    # Sort by avg_nna02 descending and take top 5
    result = result.sort_values('avg_nna02', ascending=False).head(5)

    # Rename columns to match expected output format if necessary, but the question asks for:
    # "Which 5 values of 'Feel safe at home?' ... have the highest average ... and the number of these households."
    # It implies returning the value of vlh04, the average, and the count.
    # Let's rename for clarity.
    result = result.rename(columns={
        'vlh04': 'feel_safe_at_home',
        'avg_nna02': 'average_non_ag_business',
        'count': 'number_of_households'
    })

    return result