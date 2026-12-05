import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Filter households where "House window bars street?" (vlh07b) is "Yes" (1)
    # and "Last 5 years HH: lost viv/neg natural disaster" (se01d) is "Yes" (1)
    mask_vlh = df_vlh["vlh07b"] == 1.0
    mask_se = df_se["se01d"] == 1.0
    
    # Merge on folio to get households satisfying both conditions
    df_merged = df_vlh.merge(df_se, on="folio", how="inner")
    df_filtered = df_merged[mask_vlh & mask_se]

    if df_filtered.empty:
        return pd.DataFrame({"state": [], "avg_age": []})

    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }

    # Join with portad to get edad and ent (state code)
    df_with_portad = df_filtered.merge(df_portad, on="folio", how="left")

    # Calculate average age for each state
    df_state_avg = df_with_portad.groupby("ent").agg({
        "edad": "mean",
        "folio": "count"
    }).reset_index()
    df_state_avg.columns = ["state_code", "avg_age", "count"]

    # Calculate global average age for the filtered set
    global_avg_age = df_with_portad["edad"].mean()

    # Filter states where avg_age > global_avg_age
    df_above_global = df_state_avg[df_state_avg["avg_age"] > global_avg_age]

    # Sort by avg_age descending and take top 5
    df_top5 = df_above_global.sort_values(by="avg_age", ascending=False).head(5)

    # Map state codes to names and select columns
    df_result = df_top5.merge(
        pd.DataFrame({"state_code": df_top5["state_code"]}, dtype=int),
        left_on="state_code",
        right_on="state_code",
        how="left"
    )
    
    # Create mapping series for efficient lookup
    state_names = pd.Series(state_map, index=state_map.keys())
    df_result["state"] = df_result["state_code"].map(state_names)

    # Select and order columns
    df_final = df_result[["state", "avg_age"]].copy()
    df_final["avg_age"] = df_final["avg_age"].round(2) # Optional rounding for readability, though not strictly required

    return df_final