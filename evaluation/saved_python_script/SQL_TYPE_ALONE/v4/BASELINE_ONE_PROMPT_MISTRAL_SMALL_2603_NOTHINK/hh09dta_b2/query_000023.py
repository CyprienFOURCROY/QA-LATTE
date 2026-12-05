import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]

    # Calculate average nna02 (ignoring NaN)
    avg_nna02 = df_nna['nna02'].mean()

    # Filter households with nna02 > average and nna01 == 1 (Yes)
    filtered_nna = df_nna[(df_nna['nna02'] > avg_nna02) & (df_nna['nna01'] == 1.0)]

    # Filter households with vlh14a == 1 (Yes) from the filtered_nna households
    filtered_vlh = df_vlh[df_vlh['folio'].isin(filtered_nna['folio']) & (df_vlh['vlh14a'] == 1.0)]

    # Merge with portad to get state information
    merged = pd.merge(filtered_vlh, df_portad, on='folio')

    # Count households by state
    result = merged['ent'].value_counts().reset_index()
    result.columns = ['State', 'Count']
    result = result.sort_values('Count', ascending=False)

    return result