import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }

    # Filter 1: "Borrowed helped HH events" is "Borrowed" (se05_1a == 1)
    # Filter 2: "HHM owns motor vehicle?" is "Yes" (ah03d == 1)
    # Filter 3: "People willing to help their neighbors?" is "Completely agree" (1) or "Agree" (2) (vlh01l in [1, 2])
    # Filter 4: "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    
    mask = (
        (df_se['se05_1a'] == 1) &
        (df_ah['ah03d'] == 1) &
        (df_vlh['vlh01l'].isin([1, 2])) &
        (df_nna['nna01'] == 1)
    )
    
    df_filtered = df_portad[mask].merge(df_nna[mask], on='folio')
    
    # Calculate average of nna02 over all filtered households (ignoring NaN)
    avg_nna02_overall = df_filtered['nna02'].mean()
    
    # Group by State (ent) and calculate average nna02
    # ent is float32, need to map to string for grouping or keep as is
    grouped = df_filtered.groupby('ent')['nna02'].mean()
    
    # Filter groups where average > overall average
    valid_states = grouped[grouped > avg_nna02_overall].sort_values(ascending=False)
    
    # Get top 5
    top_5 = valid_states.head(5)
    
    # Create result dataframe
    result = []
    for state_code, avg_val in top_5.items():
        result.append({
            "State": state_map.get(int(state_code), f"State_{int(state_code)}"),
            "average_nna02": avg_val
        })
    
    return pd.DataFrame(result)