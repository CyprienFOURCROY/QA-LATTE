import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_nna = tables["ii_nna"]

    # Merge the dataframes on 'folio'
    df_merged = pd.merge(df_portad, df_su, on='folio')
    df_merged = pd.merge(df_merged, df_nna, on='folio')

    # Filter the data
    df_filtered = df_merged[(df_merged['su01'] == 1) & (df_merged['nna01'] == 2)]

    # Group by 'ent' and calculate the average 'su237' and count of households
    df_grouped = df_filtered.groupby('ent')[['su237']].agg(['mean', 'count']).reset_index()

    # Filter the grouped data
    df_result = df_grouped[(df_grouped['mean'] >= 2000) & (df_grouped['count'] >= 50)]

    # Rename the columns
    df_result = df_result.rename(columns={'ent': 'State', 'mean': 'average_expense', 'count': 'number_of_households'})

    # Sort the result
    df_result = df_result.sort_values(by='average_expense', ascending=False)

    return df_result[['State', 'average_expense', 'number_of_households']]