import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # 1. Calculate the average "Age Interviewed" for households whose "HHM owns/shares non-ag business" is "No" (nna01 = 2)
    df_no_nna = df_nna[df_nna['nna01'] == 2]
    
    if df_no_nna.empty:
        # Handle case where no households have nna01 = 2 to avoid division by zero or NaN average
        avg_age_no_nna = np.nan
    else:
        avg_age_no_nna = df_portad[df_portad['folio'].isin(df_no_nna['folio'])]['edad'].mean()

    # 2. Merge the tables
    df_merged = pd.merge(df_portad, df_nna, on='folio', how='inner')

    # 3. Filter for households where "HHM owns/shares non-ag business" is "Yes" (nna01 = 1)
    df_yes_nna = df_merged[df_merged['nna01'] == 1].copy()

    # 4. Filter for households where "Age Interviewed" is greater than the calculated average
    if pd.isna(avg_age_no_nna):
        # If the average is NaN, no comparison can be made meaningfully, return empty result
        result = pd.DataFrame({
            'Household ID': [],
            'Age Interviewed': [],
            'HHM owns/shares non-ag business': []
        })
    else:
        filtered_df = df_yes_nna[df_yes_nna['edad'] > avg_age_no_nna]
        
        # 5. Select required columns
        result = filtered_df[['folio', 'edad', 'nna01']]

    return result