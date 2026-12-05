import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Map 'ls' (Individual ID) to 'folio' (Household ID)
    # Since each household has multiple individuals, we need to aggregate the security feeling per household.
    # We assume that if ANY individual in a household feels "Very safe" or "Safe", the household is considered safe.
    # However, the question asks for "households for which the answer... is 'Very safe' or 'Safe'".
    # This implies we need to determine the household-level status.
    # Let's map individual responses to households.
    
    # Create a mapping from folio to the set of responses for vlh04
    # We will create a boolean column per household indicating if they are safe.
    
    # First, let's group by folio and check if any individual reported "Very safe" (1) or "Safe" (2)
    # Note: The sample shows vlh04 values like 1, 2, 3, 4.
    # 1: Very safe, 2: Safe, 3: Unsafe, 4: Very unsafe.
    
    # Merge vlh04 with portad to get state and age
    # We need to ensure we are matching on folio.
    
    # Step 1: Identify safe households
    # Group by folio, check if min(vlh04) <= 2 (since 1 and 2 are safe)
    # Actually, we just need to know if the household has at least one safe response? 
    # Or is the household status defined by a specific respondent? 
    # Given the data structure (multiple individuals per household), usually household-level variables are aggregated.
    # The most logical interpretation for "households for which the answer is..." in a multi-respondent survey 
    # where the variable is asked to individuals is to consider the household safe if the primary respondent or any respondent says so.
    # However, often in these datasets, the household variable is consistent or we take the mode/first.
    # Let's assume the condition applies if ANY individual in the household reports being safe.
    
    safe_mask = df_vlh.groupby('folio')['vlh04'].apply(lambda x: (x == 1).any() or (x == 2).any())
    
    # Filter portad to only include safe households
    df_safe = df_portad.merge(safe_mask.reset_index(), on='folio', how='inner')
    
    # Map 'ent' to State names
    ent_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila', 6: 'Colima',
        7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato', 12: 'Guerrero',
        13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán', 17: 'Morelos',
        18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla', 22: 'Querétaro',
        25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala', 30: 'Veracruz',
        31: 'Yucatán', 32: 'Zacatecas'
    }
    
    df_safe['State'] = df_safe['ent'].map(ent_map)
    
    # Group by State and calculate average age and count
    # We need to average 'edad' across the individuals in each household? 
    # The question asks for "average 'Age Interviewed' of these households".
    # Since 'edad' is per individual, and a household has multiple individuals, 
    # the "average age of the household" is typically the mean of the ages of all individuals in that household.
    # Then we average those household averages by state.
    # Alternatively, it could mean the average of all individual ages in those households grouped by state.
    # Mathematically, (Sum of all ages in state) / (Total individuals in state) is the same as 
    # Average of (Household Average Ages) if we weight by household count? No.
    # "Average Age Interviewed of these households" -> Usually implies the mean of the 'edad' column for the rows belonging to these households.
    # Let's calculate the mean of 'edad' for the filtered rows per state.
    
    result = df_safe.groupby('State')['edad'].agg(['mean', 'count']).reset_index()
    result.columns = ['State', 'average_age', 'count']
    
    # Filter for count >= 3
    result = result[result['count'] >= 3]
    
    # Sort by average_age descending and take top 5
    result = result.sort_values(by='average_age', ascending=False).head(5)
    
    # Reorder columns to match expected output format if necessary, but standard is State, average_age, count
    # The question asks: "Which 5 values of 'State' ... have the highest average ... For each, also give that average, and the number"
    # So columns: State, average_age, count
    
    return result