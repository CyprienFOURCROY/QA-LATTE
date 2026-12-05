import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }
    
    # Merge portad and ah on folio
    merged = df_portad.merge(df_ah, on="folio", how="inner")
    
    # Filter where HHM owns motor vehicle (ah03d == 1)
    # Note: ah03d is 'float32' in schema, values are 1 or 3
    filtered = merged[merged["ah03d"] == 1.0]
    
    # Map state codes to names
    filtered["State"] = filtered["ent"].map(state_map)
    
    # Group by State and calculate average age and count
    result = filtered.groupby("State", as_index=False).agg(
        avg_age=("edad", "mean"),
        count=("folio", "count")
    )
    
    # Sort by avg_age descending and take top 5
    result = result.sort_values("avg_age", ascending=False).head(5)
    
    # Reorder columns to match expected output format (State, avg_age, count)
    result = result[["State", "avg_age", "count"]]
    
    return result