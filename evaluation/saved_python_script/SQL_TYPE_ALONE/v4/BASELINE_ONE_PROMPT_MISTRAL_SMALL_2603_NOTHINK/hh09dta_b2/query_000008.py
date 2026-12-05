import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]

    # Filter households with "Last 12 months money owed credit/loans" = "Value" (crh02_1 == 1)
    # and "HHM owns/shares non-ag business" = "No" (nna01 == 2)
    merged = pd.merge(
        df_portad[df_portad['rel'] == 20.0],  # Assuming 20.0 means completed interview
        df_crh[df_crh['crh02_1'] == 1.0],
        on='folio',
        how='inner'
    )
    merged = pd.merge(
        merged,
        df_nna[df_nna['nna01'] == 2.0],
        on='folio',
        how='inner'
    )

    # Get state counts
    state_counts = merged['ent'].value_counts().head(5)

    # Prepare result DataFrame
    result = pd.DataFrame({
        'state': state_counts.index,
        'household_count': state_counts.values
    })

    # Add column for households with answer to "Whose diseased?" (se03ba_1)
    # We need to check if any of the se03ba_* columns is not NaN
    df_se = tables["ii_se"]
    merged_with_se = pd.merge(
        merged,
        df_se,
        on='folio',
        how='left'
    )

    # Check if any se03ba_* column is not NaN
    se03ba_cols = [col for col in df_se.columns if col.startswith('se03ba_')]
    merged_with_se['has_se03ba_answer'] = merged_with_se[se03ba_cols].notna().any(axis=1)

    # Count households with se03ba answer for each state
    state_se_counts = merged_with_se.groupby('ent')['has_se03ba_answer'].sum().reindex(state_counts.index, fill_value=0)

    result['households_with_se03ba_answer'] = state_se_counts.values

    return result