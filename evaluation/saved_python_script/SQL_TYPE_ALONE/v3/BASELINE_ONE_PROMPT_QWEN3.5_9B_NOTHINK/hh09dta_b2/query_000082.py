import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Merge the two tables on 'folio'
    merged_df = pd.merge(df_portad, df_nna, on='folio', how='inner')
    
    # Filter for households where "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    yes_group = merged_df[merged_df['nna01'] == 1]
    
    # Filter for households where "HHM owns/shares non-ag business" is "No" (nna01 == 2)
    no_group = merged_df[merged_df['nna01'] == 2]
    
    # Compute the average age for the "No" group
    avg_age_no = no_group['edad'].mean()
    
    # Filter the "Yes" group for those with age greater than the computed average
    result_df = yes_group[yes_group['edad'] > avg_age_no]
    
    # Select the required columns and rename them as per the question
    result_df = result_df[['folio', 'edad', 'nna01']].copy()
    result_df.columns = ['Household ID', 'Age Interviewed', 'HHM owns/shares non-ag business']
    
    return result_df