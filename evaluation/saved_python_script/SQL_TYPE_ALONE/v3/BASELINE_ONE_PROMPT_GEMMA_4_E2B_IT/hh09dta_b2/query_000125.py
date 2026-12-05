import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # 1. Filter ii_nna_enriched for households where "HHM owns/shares non-ag business" is "Yes" (nna01 = 1)
    df_nna = tables["ii_nna_enriched"]
    df_filtered = df_nna[df_nna['nna01'] == 1].copy()

    # 2. Calculate total "Value electronic device" (ah04e_2) per household
    df_ah = tables["ii_ah_enriched"].copy()
    df_ah_agg = df_ah.groupby('folio')['ah04e_2'].sum().reset_index(name='total_value_electronic_device')

    # 3. Calculate total "Last 12 months quantity sold: dairy products" (inr03a) per household
    df_inr = tables["ii_inr_enriched"].copy()
    df_inr_agg = df_inr.groupby('folio')['inr03a'].sum().reset_index(name='total_dairy_products_sold')

    # 4. Merge the filtered NNA data with aggregated metrics
    df_result = df_filtered.merge(df_ah_agg, on='folio', how='left')
    df_result = df_result.merge(df_inr_agg, on='folio', how='left')

    # 5. Merge with ii_portad to get Age Interviewed (edad)
    df_portad = tables["ii_portad"].copy()
    df_final = df_result.merge(df_portad[['folio', 'edad']], on='folio', how='left')

    # 6. Select and rename final required columns
    result = df_final[[
        'folio',
        'edad',
        'total_value_electronic_device',
        'total_dairy_products_sold',
        'nna02'
    ]].rename(columns={
        'folio': 'Household ID',
        'edad': 'Age Interviewed',
        'total_value_electronic_device': 'Value electronic device',
        'total_dairy_products_sold': 'Last 12 months quantity sold: dairy products',
        'nna02': 'Last 12 months number non-ag business owned/shared'
    })

    return result