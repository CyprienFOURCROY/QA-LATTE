import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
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
    
    # Merge portad (state) with in (income) on folio
    merged = df_portad.merge(df_in, on="folio", how="inner")
    
    # Select columns: state code, and the specific income column
    # in01a10_1 is "Participates... and received income", in01a10_2 is "Amount"
    # The question asks for "Amount received directly Other Government Program"
    # Looking at ii_in_enriched.txt:
    # in02a10: Amount received directly Other Government Program.
    # in01a10_1 / in01a10_2 seem to be participation status and amount for "Other Government Program" in a different context (maybe total vs direct? or just participation).
    # Let's re-read carefully.
    # ii_in_enriched.txt:
    # Column "in01a10_1" means: Last 12 months amount received Other Government Program. (Values: 1, 2, 3, 8) -> This looks like a status code, not an amount.
    # Column "in01a10_2" means: Last 12 months amount received Other Government Program. (Values: float) -> This is likely the amount.
    # Column "in02a10" means: Amount received directly Other Government Program. (Values: float) -> This is explicitly "directly".
    # The question asks for "Amount received directly Other Government Program".
    # So we should use column "in02a10".
    
    # Filter out NaN values
    valid_data = merged.dropna(subset=["in02a10"])
    
    if valid_data.empty:
        return pd.DataFrame({"state_name": [], "max_amount": []})
    
    # Group by state code and find max amount
    grouped = valid_data.groupby("ent")["in02a10"].max().reset_index()
    grouped.columns = ["state_code", "max_amount"]
    
    # Sort by max_amount descending and take top 5
    top_5 = grouped.nlargest(5, "max_amount")
    
    # Map state codes to names
    top_5["state_name"] = top_5["state_code"].map(state_map)
    
    # Select and order columns
    result = top_5[["state_name", "max_amount"]]
    
    return result