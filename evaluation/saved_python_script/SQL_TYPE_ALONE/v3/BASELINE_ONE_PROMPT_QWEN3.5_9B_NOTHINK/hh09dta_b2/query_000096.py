import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    
    # Filter households where "Feel safe at home?" (vlh04) is "Unsafe" (3) or "Very unsafe" (4)
    # Note: The question asks about households. The table ii_vlh contains individual records but the question implies aggregating at the household level (folio).
    # We assume the condition applies to the household if any member reports it, or we aggregate the boolean condition per household.
    # Given the data structure, we will filter rows in ii_vlh where vlh04 is 3 or 4, then group by folio to get unique households.
    
    df_vlh = tables["ii_vlh"]
    
    # Create a boolean mask for unsafe conditions
    unsafe_mask = (df_vlh['vlh04'] == 3) | (df_vlh['vlh04'] == 4)
    
    # Get unique folios that have at least one unsafe report
    unsafe_folios = df_vlh[unsafe_mask]['folio'].unique()
    
    # Filter the portad table to only include these households
    df_filtered = df_portad[df_portad['folio'].isin(unsafe_folios)]
    
    # Group by State ('ent') and Age ('edad')
    # We need to calculate the average age per state and count the number of households per state
    # Since a household might appear multiple times in portad (if multiple individuals are interviewed), 
    # we should count unique households per state.
    
    # First, let's ensure we are counting unique households per state
    # Group by ent and folio to get unique households per state
    df_households = df_filtered.groupby(['ent', 'folio']).size().reset_index(name='household_count')
    
    # Now group by ent to get the average age and count of households
    # We need to average the 'edad' values. If a household has multiple entries, we average their ages.
    # Then we count the number of households (unique folios) for that state.
    
    # Step 1: Calculate average age per household (folio)
    df_avg_age = df_filtered.groupby('folio')['edad'].mean().reset_index(name='avg_age')
    
    # Step 2: Merge with household counts
    df_merged = df_avg_age.merge(df_households, on='folio', how='left')
    
    # Step 3: Group by State ('ent')
    result = df_merged.groupby('ent').agg(
        avg_age=('avg_age', 'mean'),
        num_households=('household_count', 'sum')
    ).reset_index()
    
    # Filter states with at least 20 households
    result = result[result['num_households'] >= 20]
    
    # Sort by average age descending and take top 5
    result = result.sort_values('avg_age', ascending=False).head(5)
    
    # Rename columns to match expected output format if necessary, but the prompt asks for specific values
    # The question asks: "Which 5 values of 'State' ... have the highest average 'Age Interviewed' ... For each, also give that average, and the number of these households."
    # We need to map the 'ent' code to the state name.
    
    state_map = {
        2: "Baja California",
        3: "Baja California Sur",
        4: "Campeche",
        5: "Coahuila",
        6: "Colima",
        7: "Chiapas",
        9: "Distrito Federal",
        10: "Durango",
        11: "Guanajuato",
        12: "Guerrero",
        13: "Hidalgo",
        14: "Jalisco",
        15: "Estado de México",
        16: "Michoacán",
        17: "Morelos",
        18: "Nayarit",
        19: "Nuevo León",
        20: "Oaxaca",
        21: "Puebla",
        22: "Querétaro",
        25: "Sinaloa",
        26: "Sonora",
        28: "Tamaulipas",
        29: "Tlaxcala",
        30: "Veracruz",
        31: "Yucatán",
        32: "Zacatecas"
    }
    
    result['State'] = result['ent'].map(state_map)
    
    # Select and order columns: State, avg_age, num_households
    result = result[['State', 'avg_age', 'num_households']]
    
    return result