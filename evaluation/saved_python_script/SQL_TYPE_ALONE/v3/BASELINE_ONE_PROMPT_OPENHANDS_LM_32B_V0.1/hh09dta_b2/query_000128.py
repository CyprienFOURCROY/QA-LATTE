import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]

    # Filter households based on conditions
    filtered_households = (
        df_portad
        .merge(df_inr, on="folio")
        .merge(df_su, on="folio")
        .query("ent == 20 and inr02a == 1 and su01 == 1")
    )

    # Count households and those with recorded expenses
    result = (
        filtered_households
        .groupby("ent")
        .agg(
            total_households=("folio", "nunique"),
            households_with_expense=("su231", lambda x: (x.notna()).sum())
        )
        .reset_index()
    )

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
    
    result["state"] = result["ent"].map(state_map)
    
    # Select relevant columns
    result = result[["state", "total_households", "households_with_expense"]]
    
    return result