import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]
    df_su = tables["ii_su"]

    # Merge tables on 'folio'
    merged = df_vlh.merge(df_portad, on='folio', how='inner')
    merged = merged.merge(df_nna, on='folio', how='inner')
    merged = merged.merge(df_su, on='folio', how='inner')

    # Filter households where "Locality situations make feel unsafe?" is "Yes" (vlh01j_1 == 1)
    unsafe_locality = merged[merged['vlh01j_1'] == 1.0]

    # Calculate average "# Total plots/pieces of land" (su03) ignoring missing values
    avg_su03 = unsafe_locality['su03'].mean()

    # Filter households where su03 > average_su03
    filtered = unsafe_locality[unsafe_locality['su03'] > avg_su03]

    # Filter out households with missing "Feel safe at home?" (vlh04)
    filtered = filtered.dropna(subset=['vlh04'])

    # Group by "Feel safe at home?" (vlh04) and calculate average "Last 12 months number non-ag business owned/shared" (nna02)
    grouped = filtered.groupby('vlh04').agg(
        avg_nna02=('nna02', 'mean'),
        count=('nna02', 'size')
    ).reset_index()

    # Sort by avg_nna02 descending and take top 5
    top5 = grouped.sort_values('avg_nna02', ascending=False).head(5)

    # Rename columns for clarity
    result = top5.rename(columns={
        'vlh04': 'Feel safe at home?',
        'avg_nna02': 'Average Last 12 months number non-ag business owned/shared',
        'count': 'Number of households'
    })

    return result