import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Filter for Jalisco (ent == 14)
    # Note: Metadata says 14 is Jalisco.
    df_jalisco = df_portad[df_portad['ent'] == 14]

    # Filter for "Do not have savings" (crh01_1a == 1)
    # Filter for "Do not have debts" (crh03_1 == 3)
    # We need to join on 'folio'
    df_filtered = df_jalisco.merge(
        df_crh[df_crh['crh01_1a'] == 1 & df_crh['crh03_1'] == 3][['folio']],
        on='folio',
        how='inner'
    )

    # Now we need to check for "HHM owns motor car?" (ah03d1)
    # The question asks for the number of household records per value of "HHM owns motor car?"
    # "HHM owns motor car?" is column 'ah03d1' in ii_ah.
    # We need to merge the filtered households with the ah table on 'folio'.
    
    # Merge with ah table
    df_merged = df_filtered.merge(
        df_ah[['folio', 'ah03d1']],
        on='folio',
        how='inner'
    )

    # The question asks: "For each value of number of household records ... with a recorded 'HHM owns motor car?' ... what is the number of household records ... per household and the number of these households?"
    # This phrasing is slightly ambiguous. It likely means:
    # Group by the value of 'ah03d1' (which can be 1, 3, or NaN) and count the number of households in each group.
    # Then sort by count descending.
    
    # Drop rows where ah03d1 is NaN if the question implies "recorded" means non-null.
    # "with a recorded 'HHM owns motor car?'" usually implies the column has a value.
    # However, in survey data, "recorded" might just mean the column exists.
    # Given the context of "For each value of number of household records ... with a recorded ...", it suggests grouping by the values present.
    # Let's assume we group by the actual values in 'ah03d1'.
    
    # If 'recorded' implies non-null:
    df_non_null = df_merged.dropna(subset=['ah03d1'])
    
    # Count occurrences of each value in ah03d1
    result = df_non_null.groupby('ah03d1').size().reset_index(name='count')
    
    # Sort by count descending
    result = result.sort_values(by='count', ascending=False)
    
    # Rename columns to match expected output format if necessary, but standard is usually the key and count.
    # The question asks for "the number of household records ... per household and the number of these households".
    # This maps to: value of ah03d1 (per household status) and count (number of households).
    
    return result