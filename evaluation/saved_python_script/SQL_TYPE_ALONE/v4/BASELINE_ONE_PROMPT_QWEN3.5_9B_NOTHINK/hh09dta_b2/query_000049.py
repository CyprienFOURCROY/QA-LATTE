import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]

    # Filter 1: "Last 12 months amount received scholarship not progresa?" is "Value in pesos"
    # This corresponds to in01b_1 == 1.0
    mask_in = df_in["in01b_1"] == 1.0

    # Filter 2: "Age in which he arrived in house?" is at least 0
    # This corresponds to vlh03 >= 0.0
    mask_vlh_age = df_vlh["vlh03"] >= 0.0

    # Filter 3: "Last 12 months number non-ag business owned/shared" is at least 1
    # This corresponds to nna02 >= 1.0
    mask_nna = df_nna["nna02"] >= 1.0

    # Merge all tables on 'folio'
    df_merged = df_portad.merge(df_nna, on="folio", how="inner")
    df_merged = df_merged.merge(df_vlh, on="folio", how="inner")
    df_merged = df_merged.merge(df_in, on="folio", how="inner")

    # Apply all filters
    df_filtered = df_merged[mask_in] & mask_vlh_age & mask_nna

    # Group by 'ent' (State)
    # Calculate average of vlh03 and sum of nna02 for each state
    grouped = df_filtered.groupby("ent").agg(
        avg_vlh03=("vlh03", "mean"),
        total_nna02=("nna02", "sum"),
        count=("folio", "count")
    ).reset_index()

    # Filter groups where average "Age in which he arrived in house?" < 60
    # and total "Last 12 months number non-ag business owned/shared" > 0
    df_filtered_groups = grouped[
        (grouped["avg_vlh03"] < 60) & (grouped["total_nna02"] > 0)
    ].copy()

    # Sort by total_nna02 descending and take top 10
    df_top10 = df_filtered_groups.sort_values(by="total_nna02", ascending=False).head(10)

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

    df_top10["State"] = df_top10["ent"].map(state_map)

    # Select and rename columns for output
    result = df_top10[["State", "total_nna02", "avg_vlh03"]].copy()
    result.columns = ["State", "total_last_12_months_non_ag_business", "average_age_arrived"]

    return result