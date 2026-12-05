import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_portad = tables["ii_portad"]

    # Households where "Last 12 months HHM produce/sell fattening animals" == Yes (1)
    mask = df_inr["inr02j"] == 1.0
    df_inr_yes = df_inr.loc[mask, ["folio"]]

    # Merge with portad to get State
    df_merged = pd.merge(df_inr_yes, df_portad[["folio", "ent"]], on="folio", how="left")

    # Count number of such households per State
    state_counts = df_merged.groupby("ent")["folio"].nunique().reset_index(name="num_households")

    # Only states with at least 5 such households
    state_counts = state_counts[state_counts["num_households"] >= 5]

    # Compute average across states occurring among these households
    avg = state_counts["num_households"].mean()

    # Only states with number > average
    state_counts = state_counts[state_counts["num_households"] > avg]

    # Sort from highest to lowest
    state_counts = state_counts.sort_values("num_households", ascending=False).reset_index(drop=True)

    # Map ent code to state name
    ent_map = {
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
    state_counts["State"] = state_counts["ent"].map(ent_map)
    state_counts = state_counts[["State", "num_households"]]

    return state_counts