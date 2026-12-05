import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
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

    # Filter ii_portad: edad >= 30
    df_portad = df_portad[df_portad['edad'] >= 30]

    # Filter ii_inr: inr02k (fattening animals) == 3 (No)
    # Note: Sample shows 3.0 for No.
    df_inr = df_inr[df_inr['inr02k'] == 3.0]

    # Filter ii_vlh:
    # 1. vlh01a (House wire/sting/grating/colter?) == 3 (No)
    # 2. vlh02_1 (Since what year lives in house?) == 1 (Yes)
    df_vlh = df_vlh[
        (df_vlh['vlh01a'] == 3.0) & 
        (df_vlh['vlh02_1'] == 1.0)
    ]

    # Merge all tables on 'folio'
    df_merged = df_portad.merge(df_inr, on='folio', how='inner')
    df_merged = df_merged.merge(df_vlh, on='folio', how='inner')

    # Map 'ent' to state names
    df_merged['state_name'] = df_merged['ent'].map(state_map)

    # Group by state_name and count households
    counts = df_merged.groupby('state_name').size().reset_index(name='count')

    # Calculate average count
    avg_count = counts['count'].mean()

    # Filter states where count > average
    filtered_counts = counts[counts['count'] > avg_count]

    # Sort by count descending and take top 5
    top_5 = filtered_counts.sort_values('count', ascending=False).head(5)

    # Return the state names
    result = top_5['state_name'].tolist()
    
    return pd.DataFrame({"state": result})