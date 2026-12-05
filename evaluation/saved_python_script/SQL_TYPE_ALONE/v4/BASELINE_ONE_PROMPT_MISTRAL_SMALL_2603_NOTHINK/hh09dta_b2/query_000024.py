import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]

    # Merge tables on 'folio'
    merged = pd.merge(df_portad, df_ah, on="folio", how="inner")
    merged = pd.merge(merged, df_inr, on="folio", how="inner")

    # Filter out rows with missing values for the relevant columns
    merged = merged[
        (merged["ah03h"].notna()) &
        (merged["inr02g"].notna())
    ]

    # Map state codes to names
    state_mapping = {
        2.0: "Baja California",
        3.0: "Baja California Sur",
        4.0: "Campeche",
        5.0: "Coahuila",
        6.0: "Colima",
        7.0: "Chiapas",
        9.0: "Distrito Federal",
        10.0: "Durango",
        11.0: "Guanajuato",
        12.0: "Guerrero",
        13.0: "Hidalgo",
        14.0: "Jalisco",
        15.0: "Estado de México",
        16.0: "Michoacán",
        17.0: "Morelos",
        18.0: "Nayarit",
        19.0: "Nuevo León",
        20.0: "Oaxaca",
        21.0: "Puebla",
        22.0: "Querétaro",
        25.0: "Sinaloa",
        26.0: "Sonora",
        28.0: "Tamaulipas",
        29.0: "Tlaxcala",
        30.0: "Veracruz",
        31.0: "Yucatán",
        32.0: "Zacatecas"
    }
    merged["state"] = merged["ent"].map(state_mapping)

    # Map ah03h values to Yes/No
    merged["ah03h_str"] = merged["ah03h"].map({1.0: "Yes", 3.0: "No"})

    # Map inr02g values to Yes/No
    merged["inr02g_str"] = merged["inr02g"].map({1.0: "Yes", 3.0: "No"})

    # Filter rows where ah03h is 1 (Yes) to have recorded value
    filtered = merged[merged["ah03h"] == 1.0]

    # Group by state, ah03h_str, inr02g_str
    grouped = filtered.groupby(["state", "ah03h_str", "inr02g_str"]).agg(
        households_with_value=("ah04h_2", "count"),
        total_households=("folio", "count")
    ).reset_index()

    # Filter groups with at least 5 households
    grouped = grouped[grouped["total_households"] >= 5]

    # Sort by households_with_value descending
    grouped = grouped.sort_values("households_with_value", ascending=False)

    # Select top 10
    result = grouped.head(10)

    # Rename columns for output
    result = result.rename(columns={
        "state": "State",
        "ah03h_str": "HHM owns financial assets/afores?",
        "inr02g_str": "Last 12 months HHM produce/sell furniture",
        "households_with_value": "Number of households with recorded value",
        "total_households": "Number of households"
    })

    # Reorder columns
    result = result[[
        "State",
        "HHM owns financial assets/afores?",
        "Last 12 months HHM produce/sell furniture",
        "Number of households with recorded value",
        "Number of households"
    ]]

    return result