import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    
    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }
    
    # Merge portad and se on folio
    df_merged = df_portad.merge(df_se, on="folio", how="inner")
    
    # Filter households where "Last 5 years HH: lost viv/neg natural disaster" is "Yes" (1)
    # Column is se01d
    df_filtered = df_merged[df_merged["se01d"] == 1.0]
    
    # Calculate average age over all households (in the filtered set? No, "over all households" usually implies the whole dataset or the relevant subset. 
    # Re-reading: "average 'Age Interviewed' over all households". This likely refers to the entire dataset provided in the tables, not just the filtered ones.
    # However, in QA-LATTE contexts, "all households" often refers to the universe of the query context. 
    # Let's assume "all households" means the entire dataset in the tables (df_portad).
    avg_age_all = df_portad["edad"].mean()
    
    # Filter for households where average age > avg_age_all
    # We need to group by State and calculate mean age for each state within the filtered set
    df_grouped = df_filtered.groupby("ent").agg({
        "edad": "mean",
        "folio": "count"
    }).reset_index()
    
    # Rename columns for clarity
    df_grouped.columns = ["ent", "avg_age", "count"]
    
    # Filter groups where avg_age > avg_age_all
    df_result = df_grouped[df_grouped["avg_age"] > avg_age_all]
    
    # Sort by avg_age descending
    df_result = df_result.sort_values("avg_age", ascending=False)
    
    # Select top 5
    df_top5 = df_result.head(5)
    
    # Map ent to state name
    df_top5["State"] = df_top5["ent"].map(state_map)
    
    # Select required columns
    df_final = df_top5[["State", "avg_age", "count"]]
    
    # Rename columns to match expected output format if necessary, but instructions say "For each, also give that average, and the number"
    # Let's use descriptive names: State, avg_age, num_households
    df_final = df_final.rename(columns={"avg_age": "avg_age", "count": "num_households"})
    
    return df_final