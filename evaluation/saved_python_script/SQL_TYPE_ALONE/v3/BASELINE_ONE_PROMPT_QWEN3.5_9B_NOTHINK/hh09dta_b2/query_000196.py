import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]

    # Merge tables on folio
    df = df_portad.merge(df_se, on="folio", how="inner")
    df = df.merge(df_ah, on=["folio", "ls"], how="inner")

    # Filter: "Borrowed helped HH events" is "Borrowed" (se05_1a == 1)
    # AND "Value electronic device?" is "Yes" (ah04e_1 == 1)
    mask = (df["se05_1a"] == 1) & (df["ah04e_1"] == 1)
    df_filtered = df[mask].copy()

    if df_filtered.empty:
        return pd.DataFrame({"state_avg": []})

    # Map State codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }

    # Calculate average "Value electronic device" (ah04e_2) per State
    # Ignore missing values (NaN)
    df_filtered["state_name"] = df_filtered["ent"].map(state_map)
    
    # Group by state_name and calculate mean of ah04e_2
    state_avgs = df_filtered.groupby("state_name", as_index=False)["ah04e_2"].mean()
    
    # Calculate the overall average of these state averages
    overall_avg = state_avgs["ah04e_2"].mean()

    # Filter states where their average is greater than the overall average
    result = state_avgs[state_avgs["ah04e_2"] > overall_avg].sort_values(by="ah04e_2", ascending=False)

    return result