import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_in = tables["ii_in"]

    # Calculate average age
    avg_age = df_portad['edad'].mean()

    # Filter households with age > average age
    older_households = df_portad[df_portad['edad'] > avg_age]

    # Merge with ii_nna to get nna01 and nna02
    merged_nna = pd.merge(older_households, df_nna, on='folio', how='inner')

    # Merge with ii_in to get in01a3_1 and in01a3_2
    merged = pd.merge(merged_nna, df_in, on='folio', how='inner')

    # Filter out rows where in01a3_1 is missing (not 3) and in01a3_2 is missing
    filtered = merged[(merged['in01a3_1'] != 3) & (~merged['in01a3_2'].isna())]

    # Group by ent (state) and in01a3_1 (TU CASA Y VIVIENDA RURAL participation)
    grouped = filtered.groupby(['ent', 'in01a3_1'])['nna02'].mean().reset_index()

    # Sort by average nna02 descending and take top 5
    top5 = grouped.sort_values('nna02', ascending=False).head(5)

    # Rename columns for clarity
    result = top5.rename(columns={
        'ent': 'State',
        'in01a3_1': 'Last 12 months amount received TU CASA Y VIVIENDA RURAL',
        'nna02': 'Average Last 12 months number non-ag business owned/shared'
    })

    return result