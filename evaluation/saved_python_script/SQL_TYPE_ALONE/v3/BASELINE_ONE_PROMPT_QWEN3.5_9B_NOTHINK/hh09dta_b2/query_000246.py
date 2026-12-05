import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }

    # Filter 1: "Last 5 years HH: unemployment/failure com HHM" is "Yes"
    # From schema: se01c. Values: 1: Yes, 3: No.
    mask_unemployment = df_se["se01c"] == 1.0

    # Filter 2: "Which type of institution HHM have savings: Do not have savings" is "Do not have savings"
    # From schema: crh01_1a. Values: 1: Do not have savings.
    mask_no_savings = df_crh["crh01_1a"] == 1.0

    # Merge tables on 'folio'
    df_merged = df_portad.merge(df_se, on="folio", how="inner")
    df_merged = df_merged.merge(df_crh, on="folio", how="inner")

    # Apply filters
    df_filtered = df_merged[mask_unemployment & mask_no_savings]

    # Group by State ('ent') and calculate average age ('edad') and count
    # Note: 'ent' is float32 in schema, but we treat it as categorical for grouping
    agg_result = df_filtered.groupby("ent").agg(
        avg_age=("edad", "mean"),
        count=("folio", "count")
    ).reset_index()

    # Filter groups with at least 50 households
    agg_result = agg_result[agg_result["count"] >= 50]

    # Sort by average age descending and take top 5
    top_5 = agg_result.nlargest(5, "avg_age")

    # Map state codes to names
    top_5["State"] = top_5["ent"].map(state_map)

    # Select and rename columns for final output
    final_df = top_5[["State", "avg_age", "count"]].copy()
    final_df.columns = ["State", "average_age", "number_of_households"]

    return final_df