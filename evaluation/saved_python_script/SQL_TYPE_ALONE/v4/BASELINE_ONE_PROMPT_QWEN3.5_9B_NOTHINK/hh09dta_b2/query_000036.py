import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households where "HHM owns financial assets/afores?" is "Yes"
    # Column: ah03h
    mask_ah = df_ah["ah03h"] == 1.0
    df_ah_filtered = df_ah[mask_ah]

    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }

    # Merge with portad to get state
    df_merged = df_ah_filtered.merge(df_portad, on="folio")
    df_merged["state_name"] = df_merged["ent"].map(state_map)

    # Filter for valid state names (in case of missing ent)
    df_merged = df_merged[df_merged["state_name"].notna()]

    # Merge with vlh to get "Since what year lives in house" (vlh02_1)
    # vlh02_1: 1=Yes, 8=DK. We consider it recorded if not NaN and not 8.
    df_merged = df_merged.merge(df_vlh, on="folio")

    # Merge with crh to get "Last 12 months money value in pesos owed credit/loans" (crh02_2)
    df_merged = df_merged.merge(df_crh, on="folio")

    # Define the target column for average calculation
    target_col = "crh02_2"
    year_col = "vlh02_1"

    # Calculate statistics per state
    # 1. Average of target_col (ignoring NaN)
    # 2. Count of households (total rows per state after filtering)
    # 3. Count of households with recorded year_col (not NaN and not 8)
    # 4. Count of households with recorded target_col (not NaN)

    stats = df_merged.groupby("state_name").agg(
        avg_debt=(target_col, "mean"),
        total_households=("folio", "count"),
        households_with_year=(year_col, lambda x: ((x.notna()) & (x != 8)).sum()),
        households_with_debt=(target_col, lambda x: x.notna().sum())
    ).reset_index()

    # Sort by average debt descending and take top 5
    result = stats.sort_values("avg_debt", ascending=False).head(5)

    # Select and rename columns for final output
    final_cols = ["State", "average_debt", "total_households", "households_with_year", "households_with_debt"]
    result = result[final_cols].rename(columns={"State": "State", "average_debt": "average_debt", "total_households": "number_of_households", "households_with_year": "number_with_recorded_year", "households_with_debt": "number_with_recorded_debt"})

    return result