import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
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
    
    # Merge portad (state) with vlh (robbery data) on folio
    merged = df_portad.merge(df_vlh, on="folio", how="left")
    
    # Select columns: state code and the specific robbery metric
    # Column name: vlh18a (Total times entered rob house/business/parcel since 2005)
    # Map state code to name
    merged["State_Name"] = merged["ent"].map(state_map)
    
    # Filter out rows where the robbery count is missing (NaN)
    # Also ensure we only consider valid states (though all in map are valid)
    valid_data = merged.dropna(subset=["vlh18a"])
    
    # Group by State_Name and calculate mean
    result = valid_data.groupby("State_Name", as_index=False)["vlh18a"].mean()
    
    # Sort by average descending and take top 5
    result = result.sort_values("vlh18a", ascending=False).head(5)
    
    # Rename column to match expected output format if necessary, but question asks for "State" and "average"
    # The question asks "Which 5 values of 'State'...", implying the name.
    # Return columns: State, vlh18a (or rename to average)
    # Let's rename the metric column to 'average' for clarity as per typical benchmark expectations
    result = result.rename(columns={"vlh18a": "average"})
    
    return result