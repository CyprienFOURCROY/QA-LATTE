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
    # Note: The sample shows nna01 as 2.0 for "No" and 1.0 for "Yes" based on metadata.
    # Metadata says: 1: Yes, 2: No.
    filtered = merged[merged["nna01"] == 1.0]
    
    # Group by state (ent)
    grouped = filtered.groupby("ent")
    
    # Calculate average of nna02 (ignoring NaN) and count
    results = []
    for state_code, group in grouped:
        avg_nna02 = group["nna02"].mean()
        count = len(group)
        if not np.isnan(avg_nna02):
            results.append({
                "state_code": state_code,
                "state_name": state_map.get(state_code, f"State_{state_code}"),
                "avg_nna02": avg_nna02,
                "count": count
            })
    
    df_results = pd.DataFrame(results)
    
    # Sort by avg_nna02 descending and take top 5
    # Ensure avg_nna02 is numeric for sorting
    df_results["avg_nna02"] = pd.to_numeric(df_results["avg_nna02"], errors='coerce')
    df_results = df_results.dropna(subset=["avg_nna02"])
    
    top5 = df_results.sort_values("avg_nna02", ascending=False).head(5)
    
    # Select columns for output
    final_df = top5[["state_name", "avg_nna02", "count"]]
    final_df.columns = ["State", "average_last_12_months_non_ag_business", "number_of_households"]
    
    return final_df