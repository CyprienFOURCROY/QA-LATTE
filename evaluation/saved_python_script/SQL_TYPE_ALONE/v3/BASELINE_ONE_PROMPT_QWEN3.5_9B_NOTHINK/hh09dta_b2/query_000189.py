import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    
    # Map the 'ent' column to state names based on the provided metadata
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
    
    # Create a copy to avoid SettingWithCopyWarning and ensure proper mapping
    df_mapped = df_portad.copy()
    df_mapped['state_name'] = df_mapped['ent'].map(state_map)
    
    # Group by state name and calculate the mean of 'edad'
    # Since 'edad' is float32, we can directly compute the mean.
    # The question asks for the average across households. 
    # In the sample, 'edad' seems to be per individual, but the grouping is by household (folio).
    # However, the question asks "average, across households, of the 'Age Interviewed'".
    # This implies we first average ages within a household (if multiple individuals) or just take the value if one.
    # Then we average those household averages? Or is it the grand mean per state?
    # "average, across households, of the 'Age Interviewed'" usually means:
    # 1. For each household, compute the average age of individuals in it.
    # 2. Then compute the average of those household averages for each state.
    
    # Step 1: Average age per household
    df_household_avg = df_mapped.groupby('folio')['edad'].mean().reset_index()
    df_household_avg.columns = ['folio', 'avg_age_per_household']
    
    # Step 2: Join with state info and aggregate by state
    df_state_avg = df_household_avg.merge(df_mapped[['folio', 'state_name']], on='folio')
    
    state_result = df_state_avg.groupby('state_name')['avg_age_per_household'].mean().reset_index()
    state_result.columns = ['State', 'Average_Age_Interviewed']
    
    # Sort from lowest to highest average
    state_result = state_result.sort_values('Average_Age_Interviewed')
    
    return state_result