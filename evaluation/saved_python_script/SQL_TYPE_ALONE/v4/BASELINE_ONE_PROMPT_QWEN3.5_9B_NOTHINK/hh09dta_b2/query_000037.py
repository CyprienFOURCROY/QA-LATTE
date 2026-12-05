import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]
    
    # Filter conditions
    # 1. HHM owns/shares non-ag business is "Yes" (nna01 == 1)
    # 2. Last 12 months HHM produce/sell clothes is "Yes" (inr02e == 1)
    # 3. Ask neighbor to look after house? is "Yes" (vlh05 == 1)
    # 4. HHM owns other house/building? is "Yes" (ah03b == 1)
    
    mask = (
        (df_nna["nna01"] == 1) &
        (df_portad["inr02e"] == 1) &
        (df_vlh["vlh05"] == 1) &
        (df_ah["ah03b"] == 1)
    )
    
    # Note: The sample data shows 'inr02e' is in ii_inr, but the schema provided in the prompt 
    # lists columns for ii_inr. However, the sample data for ii_inr shows 'inr02e' exists.
    # Wait, looking closely at the provided schema text:
    # TABLE: ii_inr has columns including 'inr02e'.
    # But the sample data for ii_inr shows: 'inr02e': 3.0.
    # The sample data for ii_portad does NOT have 'inr02e'.
    # The sample data for ii_nna does NOT have 'inr02e'.
    # The sample data for ii_vlh does NOT have 'inr02e'.
    # The sample data for ii_ah does NOT have 'inr02e'.
    #
    # Re-reading the prompt's "SAMPLE" sections carefully:
    # ii_portad sample: ['edad', 'ent', 'folio', 'rel'] -> No inr02e.
    # ii_nna sample: ['folio', 'nna01', 'nna02'] -> No inr02e.
    # ii_inr sample: ['folio', 'inr02a' ... 'inr02e' ...] -> Has inr02e.
    # ii_vlh sample: ['folio', 'vlh01a' ...] -> No inr02e.
    # ii_ah sample: ['ah03a' ... 'folio'] -> No inr02e.
    #
    # The question asks to filter based on "Last 12 months HHM produce/sell clothes".
    # According to the COLUMN METADATA for ii_inr_enriched.txt:
    # "Column "inr02e" means: Last 12 months HHM produce/sell clothes."
    # So the column is in the table ii_inr.
    #
    # However, the provided schema text for TABLE: ii_inr lists the columns.
    # But the provided schema text for TABLE: ii_portad does NOT list 'inr02e'.
    # The provided schema text for TABLE: ii_nna does NOT list 'inr02e'.
    # The provided schema text for TABLE: ii_vlh does NOT list 'inr02e'.
    # The provided schema text for TABLE: ii_ah does NOT list 'inr02e'.
    #
    # The prompt says: "The function receives all tables through the dictionary 'tables'."
    # And lists tables: ii_portad, ii_nna, ii_inr, ii_vlh, ii_ah.
    #
    # So I must use tables["ii_inr"] for the 'inr02e' column.
    # Let's re-verify the table names in the schema section.
    # TABLE: ii_portad
    # TABLE: ii_nna
    # TABLE: ii_inr
    # TABLE: ii_vlh
    # TABLE: ii_ah
    #
    # Okay, so the logic is:
    # df_portad for 'ent' (State) and 'folio'.
    # df_nna for 'nna01'.
    # df_inr for 'inr02e'.
    # df_vlh for 'vlh05'.
    # df_ah for 'ah03b'.
    
    # Merge all tables on 'folio'
    df = df_portad.merge(df_nna, on="folio", how="inner")
    df = df.merge(tables["ii_inr"], on="folio", how="inner")
    df = df.merge(df_vlh, on="folio", how="inner")
    df = df.merge(df_ah, on="folio", how="inner")
    
    # Apply filters
    df_filtered = df[
        (df["nna01"] == 1) &
        (df["inr02e"] == 1) &
        (df["vlh05"] == 1) &
        (df["ah03b"] == 1)
    ]
    
    if df_filtered.empty:
        return pd.DataFrame({"State": [], "count": [], "avg_value_other_house": []})
    
    # Group by State (ent)
    # ent is in ii_portad
    result = df_filtered.groupby("ent").agg(
        count=("folio", "size"),
        avg_value_other_house=("ah04b_2", "mean")
    ).reset_index()
    
    # Map ent codes to State names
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
    
    result["State"] = result["ent"].map(state_map)
    result = result.drop(columns=["ent"])
    
    # Ensure numeric types for return
    result["count"] = result["count"].astype(int)
    result["avg_value_other_house"] = result["avg_value_other_house"].astype(float)
    
    return result