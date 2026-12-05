import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]

    # Filter households where HHM owns/shares non-ag business is "Yes" (1)
    nna_yes = df_nna[df_nna['nna01'] == 1.0]

    # Filter households where Last 12 months HHM produce/sell clothes is "Yes" (1)
    inr_clothes_yes = df_inr[df_inr['inr02e'] == 1.0]

    # Filter households where Ask neighbor to look after house is "Yes" (1)
    vlh_ask_yes = df_vlh[df_vlh['vlh05'] == 1.0]

    # Filter households where HHM owns other house/building is "Yes" (1)
    ah_other_house_yes = df_ah[df_ah['ah03b'] == 1.0]

    # Merge all filtered dataframes on 'folio'
    merged = nna_yes.merge(inr_clothes_yes, on='folio', how='inner')
    merged = merged.merge(vlh_ask_yes, on='folio', how='inner')
    merged = merged.merge(ah_other_house_yes, on='folio', how='inner')

    # Merge with portad to get state information
    final = merged.merge(df_portad, on='folio', how='inner')

    # Group by state and calculate count and average value of other house
    result = final.groupby('ent').agg(
        num_households=('folio', 'count'),
        avg_value_other_house=('ah04b_2', lambda x: x[x.notna()].mean())
    ).reset_index()

    # Filter to include only states with at least one household
    result = result[result['num_households'] > 0]

    return result