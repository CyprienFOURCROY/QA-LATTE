import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Step 1: Calculate the average "Age Interviewed" for households where State is "Oaxaca" (ent=20) and "HHM owns/shares non-ag business" is "No" (nna01=2).
    
    # Filter for Oaxaca households (ent = 20)
    df_oaxaca = df_portad[df_portad['ent'] == 20].copy()
    
    # Merge with NNA data filtered for nna01 = 2 (No)
    df_oaxaca_no_nna = df_oaxaca.merge(
        df_nna[df_nna['nna01'] == 2], 
        on='folio', 
        how='inner'
    )
    
    # Calculate the average age
    if not df_oaxaca_no_nna.empty:
        avg_age_no_nna = df_oaxaca_no_nna['edad'].mean()
    else:
        # Handle case where the subgroup is empty (though unlikely given the dataset size)
        avg_age_no_nna = np.nan

    # Step 2: Filter for households where State is "Oaxaca" (ent=20) and "HHM owns/shares non-ag business" is "Yes" (nna01=1).
    
    # Filter for Oaxaca households (ent = 20)
    df_oaxaca_yes_nna = df_portad[df_portad['ent'] == 20].copy()
    
    # Merge with NNA data filtered for nna01 = 1 (Yes)
    df_oaxaca_yes_nna = df_oaxaca_yes_nna.merge(
        df_nna[df_nna['nna01'] == 1], 
        on='folio', 
        how='inner'
    )
    
    # Step 3: Filter the target group where "Age Interviewed" is greater than the calculated average.
    
    if not df_oaxaca_yes_nna.empty and not np.isnan(avg_age_no_nna):
        result = df_oaxaca_yes_nna[df_oaxaca_yes_nna['edad'] > avg_age_no_nna]
    else:
        result = pd.DataFrame()

    # Step 4: Select required columns
    if not result.empty:
        output = result[['folio', 'edad', 'nna01']]
        return output
    else:
        # Return an empty DataFrame if no results are found
        return pd.DataFrame({'folio': [], 'edad': [], 'nna01': []})