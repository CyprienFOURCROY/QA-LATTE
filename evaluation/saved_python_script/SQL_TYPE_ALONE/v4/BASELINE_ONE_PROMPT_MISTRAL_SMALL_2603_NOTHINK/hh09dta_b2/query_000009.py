import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_se = tables["ii_se"]

    # Filter households with at least 1 plot/piece of land
    df_su_filtered = df_su[df_su['su03'].notna() & (df_su['su03'] >= 1)]

    # Merge with portad to get state information
    merged = pd.merge(df_su_filtered, df_portad, on='folio', how='inner')

    # Filter for households where "Whose diseased?" is "The respondent"
    # This corresponds to se03ba_1 = 1, se03bb_1 = 1, or se03bc_1 = 1
    # We'll check all three columns for value 1
    se_filtered = df_se[
        (df_se['se03ba_1'] == 1) |
        (df_se['se03bb_1'] == 1) |
        (df_se['se03bc_1'] == 1)
    ]

    # Merge with the previous result
    final_merged = pd.merge(merged, se_filtered, on='folio', how='inner')

    # Group by state and calculate required statistics
    result = final_merged.groupby('ent').agg(
        avg_plots=('su03', 'mean'),
        count=('su03', 'size')
    ).reset_index()

    # Filter states with at least 5 households
    result = result[result['count'] >= 5]

    # Sort by average plots descending and take top 10
    result = result.sort_values('avg_plots', ascending=False).head(10)

    # Rename columns for output
    result = result.rename(columns={
        'ent': 'State',
        'avg_plots': 'Average_Total_Plots',
        'count': 'Number_of_Households'
    })

    # Reorder columns
    result = result[['State', 'Average_Total_Plots', 'Number_of_Households']]

    return result