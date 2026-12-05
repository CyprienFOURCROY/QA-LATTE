import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]

    # Map state code to name
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }

    # Step 1: Filter households where State is "Oaxaca"
    # 'ent' is the state code. Oaxaca is 20.
    oaxaca_df = df_portad[df_portad['ent'] == 20].copy()

    # Step 2: Calculate the average "Age Interviewed" (edad) over ALL households in Oaxaca
    # This is done BEFORE applying the other filters.
    avg_age_oaxaca = oaxaca_df['edad'].mean()

    # Step 3: Filter for "HHM owns/shares non-ag business" is "Yes"
    # In ii_nna, nna01: 1 = Yes, 2 = No
    nna_yes_df = df_nna[df_nna['nna01'] == 1]

    # Step 4: Filter for "Last 12 months money owed credit/loans" is "Value"
    # In ii_crh, crh02_1: 1 = Value, 2 = Did not incur debts, 8 = DK
    crh_value_df = df_crh[df_crh['crh02_1'] == 1]

    # Step 5: Merge the filtered tables on 'folio' to get the combined dataset
    # We need to join nna_yes_df and crh_value_df first, then join with oaxaca_df
    # Note: The problem implies we are looking at households that satisfy ALL conditions.
    # So we merge nna and crh first, then filter by oaxaca condition? 
    # Actually, the condition "State is Oaxaca" is the primary filter for the group.
    # Then within that group, we filter by nna01==1 and crh02_1==1.
    # However, the average age is calculated on the Oaxaca group BEFORE the nna/crh filters.
    
    # Let's re-read carefully:
    # "Consider the households whose "State" is "Oaxaca" and whose "HHM owns/shares non-ag business" is "Yes" and whose "Last 12 months money owed credit/loans" is "Value"."
    # This defines the target set S.
    # "whose "Age Interviewed" is greater than the average "Age Interviewed" (computed over all households whose "State" is "Oaxaca", before keeping only those whose "HHM owns/shares non-ag business" is "Yes" and whose "Last 12 months money owed credit/loans" is "Value")"
    # This confirms: Avg = mean(edad) for all rows in ii_portad where ent==20.
    # Target Set S = rows where ent==20 AND nna01==1 AND crh02_1==1.
    
    # Merge nna and crh on folio
    nna_crh_merged = nna_yes_df.merge(crh_value_df, on='folio', how='inner')
    
    # Now merge with portad to get 'edad' and 'ent'
    # We only need rows where ent == 20 (Oaxaca)
    combined = oaxaca_df.merge(nna_crh_merged, on='folio', how='inner')
    
    # Filter combined to ensure ent is 20 (redundant but safe) and keep only relevant columns
    # Actually, oaxaca_df already has ent==20. The merge brings in nna/crh data.
    # We need to ensure we are only looking at Oaxaca households in the final set.
    # Since we merged oaxaca_df (ent==20) with the others, the result is already filtered.
    
    # Step 6: Filter combined dataset where edad > avg_age_oaxaca
    filtered_df = combined[combined['edad'] > avg_age_oaxaca]
    
    # Step 7: Sort by 'edad' descending and take top 5
    top_5 = filtered_df.nlargest(5, 'edad')
    
    # Step 8: Select 'folio' and 'edad' columns
    result = top_5[['folio', 'edad']]
    
    return result