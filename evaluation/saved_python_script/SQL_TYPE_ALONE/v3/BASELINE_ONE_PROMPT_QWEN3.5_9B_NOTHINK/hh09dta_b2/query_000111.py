import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }
    
    # Merge portad and in tables on folio
    merged = df_portad.merge(df_in, on="folio", how="inner")
    
    # Filter for "Last 5 years HH: disease/accident/hospital HHM?" == "Yes"
    # Column is se01b in ii_se, but we need to merge ii_se first.
    # Wait, the schema provided does NOT include ii_se in the 'tables' dictionary keys explicitly in the example usage, 
    # but the question asks about a column from ii_se. The instructions say "Use ONLY tables present in the schema".
    # The schema lists TABLE: ii_portad, TABLE: ii_in, TABLE: ii_su, TABLE: ii_se.
    # So ii_se is available.
    
    df_se = tables["ii_se"]
    merged = merged.merge(df_se, on="folio", how="inner")
    
    # Filter where se01b == 1 (Yes)
    # Note: The sample data shows se01b as 3.0 (No) or nan. We assume 1.0 is Yes.
    filtered = merged[merged["se01b"] == 1.0]
    
    # Group by State (ent) and calculate average of in01a10_2 (Amount received directly Other Government Program)
    # in01a10_2 is the second part of the question for "Other Government Program"
    # The question asks for "Amount received directly Other Government Program".
    # Looking at ii_in_enriched.txt:
    # in01a10_1: Last 12 months amount received Other Government Program (Participation)
    # in01a10_2: Last 12 months amount received Other Government Program (Amount)
    # in02a10: Amount received directly Other Government Program
    # The question specifically says "Amount received directly Other Government Program".
    # This corresponds to column "in02a10".
    
    # Let's re-read carefully: "what is the average 'Amount received directly Other Government Program'"
    # Metadata for in02a10: "Amount received directly Other Government Program."
    # Metadata for in01a10_2: "Last 12 months amount received Other Government Program."
    # The phrase "directly" matches in02a10.
    
    grouped = filtered.groupby("ent")["in02a10"].mean()
    
    # Filter averages > 1000
    result = grouped[grouped > 1000]
    
    # Create output dataframe
    output = result.reset_index()
    output.columns = ["State", "average_amount"]
    
    # Map state codes to names for readability, though the question asks "For each value of 'State'".
    # Usually, if the column is 'ent' (float code), returning the code is safer unless specified otherwise.
    # However, the metadata defines the meaning. Let's return the code as it's the raw value.
    # If the user expects names, they would usually ask for names. The question says "value of 'State'", 
    # and the column is named 'ent' with values like 20.0.
    
    return output