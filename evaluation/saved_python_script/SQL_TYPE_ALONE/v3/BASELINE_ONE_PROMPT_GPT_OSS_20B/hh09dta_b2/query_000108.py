import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    
    # Compute average age per household
    df_avg_age = df_portad.groupby('folio')['edad'].mean().reset_index(name='avg_age')
    
    # Merge household head info with average age
    df_ah_portad = df_ah.merge(df_avg_age, on='folio', how='left')
    
    # Compute overall average age for households where motor vehicle answer is "No" (ah03d == 3)
    avg_age_no = df_ah_portad[df_ah_portad['ah03d'] == 3]['avg_age'].mean()
    
    # Merge with credit/loan info
    df_merged = df_ah_portad.merge(df_crh[['folio', 'crh02_1']], on='folio', how='left')
    
    # Filter households meeting all conditions
    df_filtered = df_merged[
        (df_merged['ah03d'] == 1) &
        (df_merged['crh02_1'] == 1) &
        (df_merged['avg_age'] > avg_age_no)
    ]
    
    # Count unique households
    total_households = df_filtered['folio'].nunique()
    
    return pd.DataFrame({"total_households": [total_households]})