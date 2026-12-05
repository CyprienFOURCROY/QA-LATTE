import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]

    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }

    # Merge tables on folio
    df = df_portad.merge(df_ah, on="folio", how="inner")
    df = df.merge(df_inr, on="folio", how="inner")

    # Filter for non-null required columns
    # "HHM owns financial assets/afores?" -> ah03h
    # "Last 12 months HHM produce/sell furniture" -> inr02g
    mask = df["ah03h"].notna() & df["inr02g"].notna()
    df = df[mask].copy()

    # Convert ah03h to binary (1=Yes, 3=No) for easier counting, but keep original for logic
    # We need to count households with a recorded "Value financial assets/afores" (ah04h_2)
    # Only for those where ah03h is not null (already filtered) and inr02g is not null (already filtered)
    
    # Create a column for the state name
    df["State"] = df["ent"].map(state_map)

    # Define the grouping columns
    group_cols = ["State", "ah03h", "inr02g"]

    # Calculate the count of households with a recorded "Value financial assets/afores" (ah04h_2)
    # ah04h_2 is the value. If it's not NaN, it's recorded.
    df["has_value_ah04h_2"] = df["ah04h_2"].notna()

    # Group by the three columns and aggregate
    agg_df = df.groupby(group_cols, dropna=False).agg(
        count_value_ah04h_2=("has_value_ah04h_2", "sum"),
        total_households=("folio", "count")
    ).reset_index()

    # Filter groups with at least 5 households
    agg_df = agg_df[agg_df["total_households"] >= 5]

    # Sort by count_value_ah04h_2 descending, then by total_households descending (tie-breaker not specified, but usually secondary sort)
    # The question asks for the 10 combinations with the highest number of households with a recorded value.
    # So primary sort is count_value_ah04h_2.
    agg_df = agg_df.sort_values(by=["count_value_ah04h_2", "total_households"], ascending=[False, False])

    # Select top 10
    top_10 = agg_df.head(10)

    # Format the output columns as requested: "State", "HHM owns financial assets/afores?", "Last 12 months HHM produce/sell furniture"
    # Map ah03h back to text
    ah03h_map = {1: "Yes", 3: "No"}
    top_10["HHM owns financial assets/afores?"] = top_10["ah03h"].map(ah03h_map)
    
    # Map inr02g back to text
    inr02g_map = {1: "Yes", 3: "No"}
    top_10["Last 12 months HHM produce/sell furniture"] = top_10["inr02g"].map(inr02g_map)

    # Select final columns
    result = top_10[["State", "HHM owns financial assets/afores?", "Last 12 months HHM produce/sell furniture", "count_value_ah04h_2", "total_households"]]
    result.rename(columns={"count_value_ah04h_2": "number of households with a recorded Value financial assets/afores", "total_households": "number of households"}, inplace=True)

    return result