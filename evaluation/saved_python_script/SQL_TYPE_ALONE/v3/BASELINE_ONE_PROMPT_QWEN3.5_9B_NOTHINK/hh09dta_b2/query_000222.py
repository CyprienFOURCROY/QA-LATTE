import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter households where "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    households_with_business = df_nna[df_nna['nna01'] == 1]
    
    # Compute the average "Age Interviewed" for these households
    avg_age_business = df_portad[df_portad['folio'].isin(households_with_business['folio'])]['edad'].mean()
    
    # Filter households where "Last 5 years HH: unemployment/failure com HHM" is "Yes" (se01c == 1)
    # Note: The column name in the schema is 'se01c'
    df_se = tables["ii_se"]
    households_unemployed = df_se[df_se['se01c'] == 1]
    
    # Join with portad to get age and state
    # We need to match on 'folio'
    result_df = df_portad.merge(
        households_unemployed[['folio', 'se01c']], 
        on='folio', 
        how='inner'
    )
    
    # Filter for age > average age computed above
    final_df = result_df[result_df['edad'] > avg_age_business]
    
    # Select required columns: Household ID (folio), Age Interviewed (edad), State (ent), Individual ID (ls)
    final_df = final_df[['folio', 'edad', 'ent', 'ls']]
    
    return final_df