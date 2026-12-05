import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_nna = tables["ii_nna"]

    # Filter households where HHM uses land for farming (su01 == 1) and doesn't own/share non-ag business (nna01 == 2)
    filtered_households = df_portad.merge(df_su, on="folio").merge(df_nna, on="folio")
    filtered_households = filtered_households[
        (filtered_households["su01"] == 1) &
        (filtered_households["nna01"] == 2)
    ]

    # Group by state and calculate average expense in workers and count
    result = filtered_households.groupby("ent").agg(
        avg_expense_workers=("su237", "mean"),
        num_households=("ent", "size")
    ).reset_index()

    # Filter states with at least 50 households and average expense >= 2000
    result = result[
        (result["num_households"] >= 50) &
        (result["avg_expense_workers"] >= 2000)
    ]

    # Sort by average expense in workers descending
    result = result.sort_values("avg_expense_workers", ascending=False)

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

    result["State"] = result["ent"].map(state_mapping)
    result = result[["State", "avg_expense_workers", "num_households"]]

    return result