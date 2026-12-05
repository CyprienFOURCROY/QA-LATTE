import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Map state codes to names
    state_map = {
        2: "Baja California",
        3: "Baja California Sur",
        4: "Campeche",
        5: "Coahuila",
        6: "Colima",
        7: "Chiapas",
        9: "Distrito Federal",
        10: "Durango",
        11: "Guanajuato",
        12: "Guerrero",
        13: "Hidalgo",
        14: "Jalisco",
        15: "Estado de México",
        16: "Michoacán",
        17: "Morelos",
        18: "Nayarit",
        19: "Nuevo León",
        20: "Oaxaca",
        21: "Puebla",
        22: "Querétaro",
        25: "Sinaloa",
        26: "Sonora",
        28: "Tamaulipas",
        29: "Tlaxcala",
        30: "Veracruz",
        31: "Yucatán",
        32: "Zacatecas"
    }
    
    # Merge portad (state) with in (income) on folio
    merged = df_portad.merge(df_in, on="folio", how="inner")
    
    # Extract state name
    merged["state_name"] = merged["ent"].map(state_map)
    
    # Identify the column for "Amount received directly Other Government Program"
    # Based on schema: in02a10
    col_amount = "in02a10"
    
    # Replace NaN with 0 as per instructions
    merged[col_amount] = merged[col_amount].fillna(0)
    
    # Group by state_name and calculate average and count
    result = merged.groupby("state_name", as_index=False).agg(
        avg_amount=[col_amount, "count"]
    )
    
    # Rename columns for clarity
    result.columns = ["state_name", "average", "num_households"]
    
    # Sort by average descending
    result = result.sort_values(by="average", ascending=False)
    
    # Select top 5
    top_5 = result.head(5)
    
    return top_5