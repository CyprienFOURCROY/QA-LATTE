import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh_enriched = tables["ii_crh_enriched"]
    df_se_enriched = tables["ii_se_enriched"]

    # Filter ii_crh_enriched for "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1)
    df_crh_filtered = df_crh_enriched[df_crh_enriched['crh02_1'] == 1]

    # Filter ii_se_enriched for "Last 5 years HH: disease/accident/hospital HHM?" is "Yes" (se01b == 1)
    df_se_filtered = df_se_enriched[df_se_enriched['se01b'] == 1]

    # Join the filtered datasets with ii_portad
    # Join on 'folio' and 'ls'
    merged_df = pd.merge(
        df_portad,
        df_crh_filtered[['folio', 'ls']],
        on=['folio', 'ls'],
        how='inner'
    )
    merged_df = pd.merge(
        merged_df,
        df_se_filtered[['folio', 'ls']],
        on=['folio', 'ls'],
        how='inner'
    )

    # Calculate the average 'edad'
    if not merged_df.empty:
        average_age = merged_df['edad'].mean()
    else:
        average_age = np.nan

    return pd.DataFrame({"average_age": [average_age]})