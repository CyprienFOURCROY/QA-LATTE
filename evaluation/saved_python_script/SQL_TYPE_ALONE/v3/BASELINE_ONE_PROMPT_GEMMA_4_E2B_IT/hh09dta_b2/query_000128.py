import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]

    # Step 1: Filter ii_inr for dairy production = Yes (inr02a = 1)
    df_inr_dairy = df_inr[df_inr['inr02a'] == 1]

    # Step 2: Filter ii_portad for State = Oaxaca (ent = 20)
    df_portad_oaxaca = df_portad[df_portad['ent'] == 20]

    # Step 3: Filter ii_su for land use = Yes (su01 = 1)
    df_su_land = df_su[df_su['su01'] == 1]

    # Step 4: Join the filtered datasets
    # Start with the intersection of the three conditions based on 'folio'
    
    # Join 1: ii_inr_dairy and ii_portad_oaxaca
    df_merged = pd.merge(df_inr_dairy, df_portad_oaxaca, on='folio', how='inner')
    
    # Join 2: Merge with ii_su_land
    df_final = pd.merge(df_merged, df_su_land, on='folio', how='inner')

    # Step 5: Group by State ('ent') and calculate counts
    
    # Count total households per State
    count_total = df_final.groupby('ent').size().reset_index(name='total_households')
    
    # Count households with recorded expense in chemical fertilizer (su231 is not NaN)
    count_fertilizer = df_final[df_final['su231'].notna()].groupby('ent').size().reset_index(name='fertilizer_expense_count')
    
    # Combine results
    result = pd.merge(count_total, count_fertilizer, on='ent', how='left')
    
    # Ensure all relevant states are present, even if counts are zero (though filtering should limit this)
    # Since the filtering criteria fix 'ent' to 20, we expect only one row.
    
    return result