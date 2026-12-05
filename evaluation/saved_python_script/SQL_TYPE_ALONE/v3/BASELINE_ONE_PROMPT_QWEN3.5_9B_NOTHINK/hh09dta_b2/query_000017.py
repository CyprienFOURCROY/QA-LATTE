import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Map state code 20 to "Oaxaca"
    df_portad['state_name'] = df_portad['ent'].map({20: 'Oaxaca'})

    # Filter for Oaxaca
    oaxaca_df = df_portad[df_portad['state_name'] == 'Oaxaca']

    # Merge with vlh table on folio
    merged_df = oaxaca_df.merge(df_vlh, on='folio', how='inner')

    # Select the target column and drop NaNs
    target_col = 'vlh18a'
    filtered_data = merged_df[target_col].dropna()

    if len(filtered_data) == 0:
        return pd.DataFrame(columns=['Household ID', 'Total times entered rob house/business/parcel since 2005'])

    # Calculate average
    avg_rob = filtered_data.mean()

    # Filter households where value > average
    result_df = merged_df[merged_df[target_col] > avg_rob][['folio', target_col]]
    result_df.columns = ['Household ID', 'Total times entered rob house/business/parcel since 2005']

    return result_df