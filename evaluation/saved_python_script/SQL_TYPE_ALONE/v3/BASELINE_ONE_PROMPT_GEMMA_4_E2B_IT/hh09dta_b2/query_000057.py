import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh_enriched"]

    # 1. Calculate the average "Age Interviewed"
    avg_age = df_portad['edad'].mean()

    # 2. Merge the tables
    # Start with portad (for age) and merge nna (for nna01)
    df_merged = pd.merge(df_portad, df_nna, on='folio', how='inner')
    
    # Merge with vlh (for vlh18a)
    df_merged = pd.merge(df_merged, df_vlh, on='folio', how='inner')

    # 3. Apply filtering criteria
    # Criterion A: "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # Criterion B: "Total times entered rob house/business/parcel since 2005" is greater than 0 (vlh18a > 0)
    # Criterion C: "Age Interviewed" (edad) is greater than the average "Age Interviewed"
    
    filtered_df = df_merged[
        (df_merged['nna01'] == 1) &
        (df_merged['vlh18a'] > 0) &
        (df_merged['edad'] > avg_age)
    ].copy()

    # 4. Select the 9 households with the highest "Age Interviewed"
    # Sort by age descending and take the top 9
    result_df = filtered_df.sort_values(by='edad', ascending=False).head(9)

    # 5. Select required output columns
    output_columns = [
        'folio',
        'edad',
        'nna01',
        'vlh18a'
    ]
    
    return result_df[output_columns]