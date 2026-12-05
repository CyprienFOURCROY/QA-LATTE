import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }
    
    # Merge portad and in tables on folio
    merged = df_portad.merge(df_in, on="folio", how="inner")
    
    # Filter households where "Amount received directly Other Government Program" (in02a10) > 0
    # Note: in02a10 is float32, might contain NaNs. We treat NaN as not > 0.
    filtered = merged[merged["in02a10"] > 0].copy()
    
    if filtered.empty:
        return pd.DataFrame({"state": [], "avg_age": [], "count": []})
    
    # Map state codes to names
    filtered["state_name"] = filtered["ent"].map(state_map)
    
    # Group by state_name and calculate average age and count
    grouped = filtered.groupby("state_name", as_index=False).agg(
        avg_age=("edad", "mean"),
        count=("folio", "count")
    )
    
    # Filter for average age > 35
    filtered_avg = grouped[grouped["avg_age"] > 35].copy()
    
    # Sort by avg_age descending and take top 5
    result = filtered_avg.sort_values("avg_age", ascending=False).head(5)
    
    # Select required columns and rename for clarity if needed, but question asks for specific values
    # "Which 5 values of 'State' ... have the highest average 'Age Interviewed'"
    # Return columns: state, average_age, number_of_households
    result = result[["state_name", "avg_age", "count"]]
    result.columns = ["State", "Average Age Interviewed", "Number of Households"]
    
    return result