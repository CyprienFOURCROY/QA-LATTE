import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_se = tables["ii_se"]
    
    # Filter households where "Last 12 months received Other Government Help?" is "Yes"
    # Column: in03c_1
    mask_in = df_in["in03c_1"] == 1.0
    
    # Filter households where "Last 5 years HH: unemployment/failure com HHM" is "Yes"
    # Column: se01c
    mask_se = df_se["se01c"] == 1.0
    
    # Merge the two conditions on 'folio'
    # Since both tables have the same number of rows and likely same order, we can align by index or merge.
    # Safest is to merge on 'folio'.
    df_filtered = df_in[mask_in].merge(
        df_se[mask_se], 
        on='folio', 
        how='inner'
    )
    
    # Now we need to join with ii_portad to get 'edad' and 'ent'
    # The filtered dataframe has 'folio'. We merge with portad.
    df_final = df_filtered.merge(
        df_portad, 
        on='folio', 
        how='inner'
    )
    
    # Group by 'ent' (State) and calculate the average of 'edad' (Age Interviewed)
    # 'ent' is float32, but represents categorical states.
    avg_age_by_state = df_final.groupby('ent')['edad'].mean().reset_index()
    avg_age_by_state.columns = ['ent', 'average_age']
    
    # Sort by average_age descending and take top 10
    top_10 = avg_age_by_state.sort_values('average_age', ascending=False).head(10)
    
    # Reorder columns to match expected output format if necessary, but usually just the data is fine.
    # The question asks for "Which 10 values of State... and that average".
    # We return the dataframe with 'ent' and 'average_age'.
    
    return top_10