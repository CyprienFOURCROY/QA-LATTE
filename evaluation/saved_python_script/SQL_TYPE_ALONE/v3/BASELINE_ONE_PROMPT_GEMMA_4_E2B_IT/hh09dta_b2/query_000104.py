import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # 1. Identify households where "Last 12 months money owed credit/loans" (crh02_1) is "Value" (which corresponds to 1)
    df_crh = tables["ii_crh"]
    
    # Filter for households where crh02_1 is '1' (Value)
    df_crh_filtered = df_crh[df_crh['crh02_1'] == 1]
    
    # Get the list of household IDs that meet the credit condition
    filtered_folios = df_crh_filtered['folio'].unique()
    
    # 2. Calculate the number of interviewed persons (ls) per household from ii_portad
    df_portad = tables["ii_portad"]
    
    # Count the number of individuals (ls) for each household (folio)
    df_portad_counts = df_portad.groupby('folio')['ls'].count().reset_index(name='num_individuals')
    
    # 3. Filter the individual counts to include only the households identified in Step 1
    df_filtered_counts = df_portad_counts[df_portad_counts['folio'].isin(filtered_folios)]
    
    # 4. Find the maximum number of interviewed persons
    if df_filtered_counts.empty:
        max_count = 0
    else:
        max_count = df_filtered_counts['num_individuals'].max()
        
    return pd.DataFrame({"max_interviewed_persons": [max_count]})