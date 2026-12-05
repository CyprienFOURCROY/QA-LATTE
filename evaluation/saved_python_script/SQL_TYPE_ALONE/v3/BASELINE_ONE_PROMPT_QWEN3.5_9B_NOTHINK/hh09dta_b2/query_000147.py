import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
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
    
    # Merge portad and vlh on folio
    df_merged = df_portad.merge(df_vlh, on="folio", how="inner")
    
    # Filter for "Entered force rob in HH: Yes, into the dwelling you currently live in" == 1
    # Column name: vlh12a
    df_filtered = df_merged[df_merged["vlh12a"] == 1.0]
    
    # Calculate average of "Total times entered rob house/business/parcel" (vlh18)
    # Only for households where vlh18 > 0
    df_with_vlh18 = df_filtered[df_filtered["vlh18"] > 0]
    avg_vlh18 = df_with_vlh18["vlh18"].mean()
    
    # Filter households where vlh18 > average
    df_final = df_with_vlh18[df_with_vlh18["vlh18"] > avg_vlh18]
    
    # Sort by vlh18 descending and take top 5
    df_top5 = df_final.sort_values(by="vlh18", ascending=False).head(5)
    
    # Prepare output columns
    df_output = df_top5[[
        "folio", 
        "vlh12a", 
        "vlh18", 
        "ent", 
        "edad"
    ]].copy()
    
    # Rename columns
    df_output.columns = ["Household ID", "Entered force rob in HH: Yes, into the dwelling you currently live in", "Total times entered rob house/business/parcel", "State", "Age Interviewed"]
    
    # Map state codes to names
    df_output["State"] = df_output["State"].map(state_map)
    
    return df_output