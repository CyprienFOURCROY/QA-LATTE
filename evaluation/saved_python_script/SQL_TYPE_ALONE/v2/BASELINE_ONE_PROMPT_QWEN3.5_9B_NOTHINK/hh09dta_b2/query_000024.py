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

    # Filter: edad >= 18 and ah03m == 1 (Yes)
    # Note: ah03m is 'HHM owns poultry?' with 1=Yes, 3=No
    filtered = merged[(merged["edad"] >= 18) & (merged["ah03m"] == 1.0)]

    # Map state code to name
    filtered["State"] = filtered["ent"].map(state_map)

    # Count households per state
    counts = filtered.groupby("State").size().reset_index(name="count")

    # Sort by count descending
    counts = counts.sort_values("count", ascending=False)

    return counts