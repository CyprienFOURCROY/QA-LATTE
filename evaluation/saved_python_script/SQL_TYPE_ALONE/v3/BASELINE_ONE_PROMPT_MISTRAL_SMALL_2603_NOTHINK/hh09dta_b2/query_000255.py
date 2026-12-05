import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    # Merge portad and crh on folio
    merged = pd.merge(df_portad, df_crh, on="folio", how="inner")

    # Filter for households with "Value" in crh02_1 (Last 12 months money owed credit/loans)
    filtered = merged[merged["crh02_1"] == 1.0]

    # Filter for households where "Feel safe at home?" is not "Very safe" (1) or missing
    # vlh04: 1=Very safe, 2=Safe, 3=Unsafe, 4=Very unsafe
    filtered = filtered[~filtered["vlh04"].isin([1.0])]

    # Replace missing values in crh02_2 (Last 12 months money value in pesos owed credit/loans) with 0
    filtered["crh02_2"] = filtered["crh02_2"].fillna(0.0)

    # Group by 'ent' (State) and 'vlh04' (Feel safe at home?)
    grouped = filtered.groupby(["ent", "vlh04"])

    # Calculate required statistics
    result = grouped.agg(
        avg_loan_amount=("crh02_2", "mean"),
        avg_age=("edad", "mean"),
        count=("folio", "size")
    ).reset_index()

    # Sort by avg_loan_amount descending and take top 10
    result = result.sort_values("avg_loan_amount", ascending=False).head(10)

    # Map numeric state codes to state names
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

    # Map state codes to names
    result["State"] = result["ent"].map(state_mapping)

    # Map vlh04 values to labels
    safety_mapping = {
        2.0: "Safe",
        3.0: "Unsafe",
        4.0: "Very unsafe"
    }

    result["Feel safe at home?"] = result["vlh04"].map(safety_mapping)

    # Select and rename columns for final output
    result = result[["State", "Feel safe at home?", "avg_loan_amount", "avg_age", "count"]]
    result.columns = ["State", "Feel safe at home?", "Average loan amount (pesos)", "Average age", "Number of households"]

    return result