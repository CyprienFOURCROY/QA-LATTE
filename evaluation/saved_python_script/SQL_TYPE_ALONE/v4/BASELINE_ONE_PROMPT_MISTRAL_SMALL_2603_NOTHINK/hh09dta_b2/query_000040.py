import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_nna = tables["ii_nna"]

    # Filter households where crafts production/sale is "Yes" (1)
    crafts_producers = df_inr[df_inr['inr02f'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(crafts_producers, df_portad, on='folio')

    # Merge with nna to get non-ag business ownership information
    merged = pd.merge(merged, df_nna, on='folio')

    # Filter out households with missing nna01 (HHM owns/shares non-ag business)
    merged = merged[merged['nna01'].notna()]

    # Group by state (ent) and nna01, count households
    grouped = merged.groupby(['ent', 'nna01']).size().reset_index(name='household_count')

    # Sort by household_count descending and take top 50
    top_50 = grouped.sort_values('household_count', ascending=False).head(50)

    # Merge with nna to get nna02 (number of non-ag businesses) information
    top_50_with_nna2 = pd.merge(top_50, df_nna, on=['folio'], how='left')

    # Calculate number of households with recorded nna02
    top_50_with_counts = top_50_with_nna2.groupby(['ent', 'nna01']).agg(
        household_count=('household_count', 'first'),
        nna02_recorded_count=('nna02', lambda x: x.notna().sum()),
        avg_age=('edad', 'mean')
    ).reset_index()

    # Round average age to 2 decimal places
    top_50_with_counts['avg_age'] = top_50_with_counts['avg_age'].round(2)

    # Rename columns for clarity
    result = top_50_with_counts.rename(columns={
        'ent': 'State',
        'nna01': 'HHM owns/shares non-ag business',
        'household_count': 'Number of households',
        'nna02_recorded_count': 'Number with recorded non-ag business count',
        'avg_age': 'Average Age Interviewed'
    })

    return result