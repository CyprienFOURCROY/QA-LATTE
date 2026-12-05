import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    
    # Merge the tables on folio to link state information with debt information
    df_merged = pd.merge(df_crh, df_portad, on='folio', how='inner')
    
    # Filter for households where crh02_1 is "Value" (represented as 1.0)
    df_filtered = df_merged[df_merged['crh02_1'] == 1.0]
    
    # Group by State (ent) and calculate the mean and count of crh02_2
    # crh02_2 represents the "Last 12 months money value in pesos owed credit/loans"
    result = df_filtered.groupby('ent')['crh02_2'].agg(['mean', 'count']).reset_index()
    result.columns = ['ent', 'average_owed', 'count']
    
    # Filter for households with an average owed value greater than 10000
    result = result[result['average_owed'] > 10000]
    
    # Sort by average owed in descending order
    result = result.sort_values(by='average_owed', ascending=False)
    
    # Select the top 10
    result = result.head(10)
    
    return result