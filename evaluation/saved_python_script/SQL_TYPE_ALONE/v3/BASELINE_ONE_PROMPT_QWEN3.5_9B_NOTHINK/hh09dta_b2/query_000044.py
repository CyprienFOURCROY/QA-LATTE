import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Map state codes to names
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
    
    # Merge portad and ah on folio
    merged = df_portad.merge(df_ah, on="folio", how="inner")
    
    # Filter for non-missing house value and valid state
    # ah04a_2 is "Value living house"
    # ent is "State"
    valid_data = merged.dropna(subset=["ent", "ah04a_2"])
    
    # Map state codes to names
    valid_data["state_name"] = valid_data["ent"].map(state_map)
    
    # Group by state name and find max house value
    max_values = valid_data.groupby("state_name")["ah04a_2"].max().reset_index()
    max_values.columns = ["State", "max_house_value"]
    
    # Sort by max_house_value descending and take top 5
    top_5 = max_values.sort_values("max_house_value", ascending=False).head(5)
    
    return top_5