import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter households in Oaxaca that own/share non-ag business
    filtered_households = df_portad[df_portad["ent"] == 20].merge(df_nna[df_nna["nna01"] == 1], on="folio")
    
    # Calculate average age interviewed per state
    result = filtered_households.groupby("ent")["edad"].mean().reset_index()
    
    # Map state codes to state names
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
    
    result["state_name"] = result["ent"].map(state_map)
    
    # Sort by average age in descending order
    result = result.sort_values(by="edad", ascending=False)
    
    return result[["state_name", "edad"]]