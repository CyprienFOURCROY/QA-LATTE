import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]

    # Filter 1: nna01 == 1 (Yes)
    mask_nna = df_nna['nna01'] == 1.0

    # Filter 2: su01 == 1 (Yes)
    mask_su = df_su['su01'] == 1.0

    # Filter 3: crh03_1 in ['Value', 'Did not pay anything in the last 12 months', 'Do not have debts']
    # Mapping based on column metadata:
    # 1: Value
    # 2: Did not pay anything in the last 12 months
    # 3: Do not have debts
    mask_crh = df_crh['crh03_1'].isin([1.0, 2.0, 3.0])

    # Combine masks
    mask_combined = mask_nna & mask_su & mask_crh

    # Apply mask to all tables to get the subset of households
    df_portad_sub = df_portad[mask_combined]
    df_vlh_sub = df_vlh[mask_combined]
    df_su_sub = df_su[mask_combined]
    df_crh_sub = df_crh[mask_combined]
    df_nna_sub = df_nna[mask_combined]

    # Merge all relevant data on 'folio'
    df_merged = df_portad_sub.merge(df_vlh_sub, on='folio', how='inner')
    df_merged = df_merged.merge(df_su_sub, on='folio', how='inner')
    df_merged = df_merged.merge(df_crh_sub, on='folio', how='inner')
    df_merged = df_merged.merge(df_nna_sub, on='folio', how='inner')

    # Filter for "People locality trustworthy?" (vlh01n) not missing
    # Possible values: 1, 2, 3, 4, 8. We keep all non-null.
    df_filtered = df_merged.dropna(subset=['vlh01n'])

    # Group by vlh01n
    grouped = df_filtered.groupby('vlh01n')

    # Calculate metrics for each group
    results = []
    for val, group in grouped:
        n_households = len(group)
        n_with_value = group['crh03_2'].notna().sum()
        avg_value = group['crh03_2'].mean()
        results.append({
            'People locality trustworthy?': val,
            'number_of_households': n_households,
            'number_with_value': n_with_value,
            'average_value': avg_value
        })

    df_results = pd.DataFrame(results)

    # Sort by number_of_households ascending
    df_results = df_results.sort_values(by='number_of_households', ascending=True)

    return df_results