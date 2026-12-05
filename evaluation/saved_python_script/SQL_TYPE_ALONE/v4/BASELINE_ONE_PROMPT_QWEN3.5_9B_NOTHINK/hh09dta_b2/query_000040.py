import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_nna = tables["ii_nna"]

    # Filter households where "Last 12 months HHM produce/sell crafts" is "Yes" (1)
    # inr02f corresponds to crafts
    mask_crafts = df_inr["inr02f"] == 1.0
    df_inr_filtered = df_inr[mask_crafts]

    # Merge with portad to get 'ent' (State) and 'edad' (Age)
    # Merge with nna to get 'nna01' (Owns non-ag business) and 'nna02' (Number)
    # We need to handle the merge carefully to keep only households present in all tables
    # Since folio is the key, we can merge sequentially or all at once.
    
    # First, merge portad and inr_filtered on folio
    df_merged1 = df_portad.merge(df_inr_filtered, on="folio", how="inner")
    
    # Then merge with nna on folio
    df_merged = df_merged1.merge(df_nna, on="folio", how="inner")

    # Filter out households with missing "HHM owns/shares non-ag business" (nna01)
    # nna01 is 1 (Yes) or 2 (No). Missing means NaN.
    df_filtered = df_merged.dropna(subset=["nna01"])

    # Map 'ent' to State names
    ent_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }
    df_filtered["State"] = df_filtered["ent"].map(ent_map)

    # Map 'nna01' to business ownership status
    nna01_map = {1: "Yes", 2: "No"}
    df_filtered["HHM_owns_non_ag"] = df_filtered["nna01"].map(nna01_map)

    # Group by State and HHM_owns_non_ag
    grouped = df_filtered.groupby(["State", "HHM_owns_non_ag"])

    # Calculate metrics:
    # 1. Count of households (size)
    # 2. Count of households with recorded nna02 (not NaN)
    # 3. Average of 'edad'
    
    results = []
    
    for (state, owns), group in grouped:
        count_total = len(group)
        count_with_nna02 = group["nna02"].notna().sum()
        avg_age = group["edad"].mean()
        
        results.append({
            "State": state,
            "HHM_owns_non_ag": owns,
            "count_households": count_total,
            "count_with_nna02": count_with_nna02,
            "avg_age": avg_age
        })

    df_results = pd.DataFrame(results)

    # Sort by count_households descending and take top 50
    df_results = df_results.sort_values(by="count_households", ascending=False).head(50)

    # Reorder columns to match typical expectations: State, HHM_owns_non_ag, count, count_with_nna02, avg_age
    # The question asks for: "Which 50 combinations... have the highest number... For each, also give that number, and the number of these households with a recorded... and average..."
    # So columns: State, HHM_owns_non_ag, count_households, count_with_nna02, avg_age
    
    return df_results[["State", "HHM_owns_non_ag", "count_households", "count_with_nna02", "avg_age"]]