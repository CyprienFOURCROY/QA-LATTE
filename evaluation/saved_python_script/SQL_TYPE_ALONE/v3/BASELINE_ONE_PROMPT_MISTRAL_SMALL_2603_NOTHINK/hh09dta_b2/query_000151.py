import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge portad and vlh on folio
    merged = pd.merge(df_portad, df_vlh, on="folio", how="inner")

    # Filter for valid vlh18a values (not NaN)
    merged = merged[merged["vlh18a"].notna()]

    # Group by state (ent) and calculate count and mean of vlh18a
    grouped = merged.groupby("ent").agg(
        num_households=("folio", "nunique"),
        avg_robbery_since_2005=("vlh18a", "mean")
    ).reset_index()

    # Filter for states with at least 5 households
    filtered = grouped[grouped["num_households"] >= 5]

    # Sort by avg_robbery_since_2005 descending
    result = filtered.sort_values("avg_robbery_since_2005", ascending=False)

    # Map state codes to names
    state_mapping = {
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

    result["state_name"] = result["ent"].map(state_mapping)

    # Select and rename columns for final output
    final_result = result[["state_name", "num_households", "avg_robbery_since_2005"]]
    final_result.columns = ["State", "Number of Households", "Average Total Times Entered Rob Since 2005"]

    return final_result