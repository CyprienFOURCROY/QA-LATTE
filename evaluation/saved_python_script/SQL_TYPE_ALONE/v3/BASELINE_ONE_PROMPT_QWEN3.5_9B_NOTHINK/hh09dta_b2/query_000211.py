import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }
    
    # Merge portad and nna on folio
    merged = df_portad.merge(df_nna, on="folio", how="inner")
    
    # Filter where nna01 == 1 (Yes)
    filtered = merged[merged["nna01"] == 1.0]
    
    # Group by state and calculate average age
    grouped = filtered.groupby("ent").agg({"edad": "mean"})
    grouped.columns = ["avg_age"]
    
    # Filter average age > 35
    result = grouped[grouped["avg_age"] > 35].sort_values("avg_age", ascending=False)
    
    # Create final dataframe with state name and avg age
    final_df = result.reset_index()
    final_df["State"] = final_df["ent"].map(state_map)
    final_df = final_df[["State", "avg_age"]]
    
    return final_df