import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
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
    
    # Merge tables on folio
    df = df_portad.merge(df_nna, on="folio", how="inner")
    df = df.merge(df_ah, on="folio", how="inner")
    
    # Filter conditions
    # 1. "Saved" (se05_1i) is 9
    # 2. "Value other house" (ah04b_2) is greater than 0
    # Note: ah04b_2 might be NaN if ah04b_1 was 8 (DK) or if not answered. 
    # The condition "greater than 0" implicitly handles NaNs by excluding them (NaN > 0 is False/NaN).
    # However, we need to be careful. If ah04b_2 is NaN, it won't be > 0.
    # If ah04b_2 is 0, it is not > 0.
    # If ah04b_2 is positive, it passes.
    
    mask_saved = df["se05_1i"] == 9
    mask_house_value = df["ah04b_2"] > 0
    
    df_filtered = df[mask_saved & mask_house_value].copy()
    
    if df_filtered.empty:
        return pd.DataFrame(columns=["State", "total_nna02", "avg_ah04b_2", "count"])
    
    # Fill missing nna02 with 0 for summation
    df_filtered["nna02_filled"] = df_filtered["nna02"].fillna(0)
    
    # Group by State
    # Map state codes to names for the final output, but keep codes for grouping if needed.
    # The question asks for "each value of State", implying the name.
    df_filtered["State_Name"] = df_filtered["ent"].map(state_map)
    
    grouped = df_filtered.groupby("State_Name").agg(
        total_nna02=("nna02_filled", "sum"),
        avg_ah04b_2=("ah04b_2", "mean"),
        count=("folio", "count")
    ).reset_index()
    
    # Filter: count > 5 AND avg_ah04b_2 > 50000
    df_result = grouped[(grouped["count"] > 5) & (grouped["avg_ah04b_2"] > 50000)]
    
    # Sort by total_nna02 descending
    df_result = df_result.sort_values("total_nna02", ascending=False)
    
    # Select columns and rename if necessary to match expected output format implicitly
    # The question asks for: State, total "Last 12 months...", average "Value other house", number of households
    result_cols = ["State", "total_nna02", "avg_ah04b_2", "count"]
    df_final = df_result[result_cols]
    
    return df_final