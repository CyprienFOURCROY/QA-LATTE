import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households with "Amount received directly Other Government Program" > 0
    filtered_households = df_in[df_in["in02a10"] > 0]["folio"]

    # Calculate the average age of these households
    avg_age = df_portad[df_portad["folio"].isin(filtered_households)]["edad"].mean()

    # Filter households in "Oaxaca" with age greater than the calculated average
    result = df_portad[
        (df_portad["ent"] == 20) & 
        (df_portad["edad"] > avg_age)
    ][["folio", "edad", "ent"]]

    # Map state code to state name
    result["ent"] = result["ent"].map({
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
    })

    return result