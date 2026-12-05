import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]

    # Filter for "Last 12 months HHM produce/sell canned goods" is "Yes" (inr02b == 1)
    # Filter for "HHM use a plot/land for showing/farming/vegetable" is "Yes" (su01 == 1)
    # Filter for "Value financial assets/afores?" is "Yes" (ah03h == 1)
    
    # Start with the most restrictive table for the specific conditions
    # We need to join on 'folio'
    
    # Filter df_inr
    mask_inr = df_inr['inr02b'] == 1.0
    df_inr_filtered = df_inr[mask_inr]
    
    # Filter df_su
    mask_su = df_su['su01'] == 1.0
    df_su_filtered = df_su[mask_su]
    
    # Filter df_ah
    mask_ah = df_ah['ah03h'] == 1.0
    df_ah_filtered = df_ah[mask_ah]
    
    # Merge all filtered tables on 'folio'
    # First merge inr and su
    temp = df_inr_filtered.merge(df_su_filtered, on='folio', how='inner')
    
    # Then merge with ah
    final_df = temp.merge(df_ah_filtered, on='folio', how='inner')
    
    # Now we have the households satisfying all three conditions
    # We need to group by 'ent' (State) and calculate average 'edad' and count
    # Note: 'ent' is in df_portad, 'edad' is in df_portad. 
    # We need to bring 'ent' and 'edad' from df_portad to the final set.
    
    # Merge with portad to get 'ent' and 'edad'
    result = final_df.merge(df_portad[['folio', 'ent', 'edad']], on='folio', how='inner')
    
    # Group by 'ent'
    grouped = result.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count_households=('folio', 'count')
    ).reset_index()
    
    # Sort by avg_age descending
    grouped = grouped.sort_values('avg_age', ascending=False)
    
    # Select top 5
    top5 = grouped.head(5)
    
    # Rename columns to match expected output format if necessary, 
    # but the question asks for "Which 5 values of State... have the highest average... For each, also give that average, and the number"
    # So columns should be: ent, avg_age, count_households
    
    return top5