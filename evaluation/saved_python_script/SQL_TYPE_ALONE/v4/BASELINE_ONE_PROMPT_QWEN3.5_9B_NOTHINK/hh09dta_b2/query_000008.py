import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]

    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    # In df_crh, this corresponds to crh02_1 == 1.0
    # Note: The sample shows 1.0 for "Value". We assume float 1.0 represents 1.
    mask_debt_value = df_crh["crh02_1"] == 1.0

    # Filter households where "HHM owns/shares non-ag business" is "No"
    # In df_nna, this corresponds to nna01 == 2.0 (based on metadata: 1: Yes, 2: No)
    mask_no_business = df_nna["nna01"] == 2.0

    # Combine masks
    mask_combined = mask_debt_value & mask_no_business

    # Get the subset of households
    df_filtered = df_portad[mask_combined]

    # Map 'ent' to state names
    df_filtered["state_name"] = df_filtered["ent"].map(state_map)

    # Count households per state
    state_counts = df_filtered.groupby("state_name").size().reset_index(name="count")

    # Sort by count descending and take top 5
    top_5_states = state_counts.sort_values("count", ascending=False).head(5)

    # For each of these households, count how many have an answer recorded to "Whose diseased?"
    # "Whose diseased?" corresponds to se03ba_1 in df_se.
    # An "answer recorded" means the value is not NaN and not 8 (DK).
    # Looking at metadata: se03ba_1 values are 1-8. 8 is DK. So we count where se03ba_1 is in [1,2,3,4,5,6,7].
    
    # Merge filtered households with se table on folio
    df_se_filtered = df_se[mask_combined]
    
    # Identify rows where se03ba_1 is a valid answer (not NaN and not 8)
    # Assuming valid answers are integers 1-7.
    valid_se03ba = df_se_filtered["se03ba_1"].notna() & (df_se_filtered["se03ba_1"] != 8)
    
    # Count valid answers per folio
    # Since we need the count of households (rows in the original filtered set) that have at least one valid answer?
    # Or the total number of answers? The question asks: "the number of these households with an answer recorded".
    # This implies a count of households (unique folios) that satisfy the condition.
    
    # Let's count unique folios in the filtered set that have a valid se03ba_1
    df_se_valid = df_se_filtered[valid_se03ba]
    households_with_answer = df_se_valid["folio"].nunique()
    
    # We need to align this count with the top 5 states.
    # The question asks: "For each [of the top 5 states], also give ... the number of these households with an answer recorded to 'Whose diseased?'."
    # This phrasing is slightly ambiguous. Does it mean:
    # A) The total number of households in the entire filtered set that have an answer? (Same for all 5)
    # B) The number of households *within that specific state* that have an answer?
    # Given the context of "For each [state]... give that number", it strongly implies B: the count restricted to that state.
    
    # Let's re-calculate the count per state for the "answer recorded" metric.
    
    # Merge filtered portad with se on folio to get state info for se records
    df_se_with_state = df_se_filtered.merge(
        df_filtered[["folio", "state_name"]], 
        on="folio", 
        how="left"
    )
    
    # Filter for valid answers in se03ba_1
    df_se_valid_state = df_se_with_state[valid_se03ba]
    
    # Group by state_name and count unique folios
    state_answer_counts = df_se_valid_state.groupby("state_name")["folio"].nunique().reset_index(name="answer_count")
    
    # Merge with top 5 states to ensure we have the answer count for each, even if 0
    result = top_5_states.merge(state_answer_counts, on="state_name", how="left")
    
    # Fill NaN with 0
    result["answer_count"] = result["answer_count"].fillna(0).astype(int)
    
    # Reorder columns to match expected output format (State, count, answer_count)
    # The question asks: "Which 5 values of 'State' ... have the highest number ... For each, also give that number, and the number of these households with an answer..."
    # So columns should be: state_name, count, answer_count
    
    return result[["state_name", "count", "answer_count"]]