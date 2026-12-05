import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]
    
    # Map 'ls' (Individual ID) to 'folio' (Household ID)
    # Assuming one-to-one mapping between individual records and households for this context
    # or that we can aggregate by folio. The question asks about "households", so we group by folio.
    
    # Step 1: Filter households where "Feel safe at home?" is "Very safe"
    # From ii_vlh: vlh04 = 1 means "Very safe"
    safe_households = df_vlh[df_vlh['vlh04'] == 1.0]
    
    # Step 2: Filter households where "HHM decide money selling: meat" is "The respondent"
    # From ii_inr: inr05c_1 = 1 means "The respondent"
    meat_respondent_households = df_inr[df_inr['inr05c_1'] == 1.0]
    
    # Step 3: Find the intersection of households (by 'folio')
    # We need to merge or join on 'folio'
    merged = safe_households.merge(meat_respondent_households, on='folio', how='inner')
    
    # Step 4: Join with ii_portad to get 'edad' (Age Interviewed) and 'ent' (State)
    # Note: ii_portad has multiple rows per household (one per individual). 
    # The question asks for "average Age Interviewed of these households".
    # This implies we should average the ages of all individuals in the household.
    final_data = merged.merge(df_portad, on='folio', how='left')
    
    # Step 5: Group by State ('ent') and calculate average age and count
    # 'ent' is a float32 code. We can group by it directly.
    result = final_data.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('folio', 'count')
    ).reset_index()
    
    # Sort by average age descending and take top 5
    top_5 = result.sort_values(by='avg_age', ascending=False).head(5)
    
    # Rename 'ent' to 'State' for clarity in output, though the prompt asks for "values of State"
    # The output format isn't strictly specified beyond being a DataFrame, but standard practice is to keep the key column.
    # Let's ensure the column names are clear.
    top_5 = top_5.rename(columns={'ent': 'State'})
    
    return top_5