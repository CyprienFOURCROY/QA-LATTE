import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]

    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }

    # Merge portad and ah on folio and ls
    df_merged = df_portad.merge(df_ah, on=["folio", "ls"], how="inner")

    # Create state name column
    df_merged["state_name"] = df_merged["ent"].map(state_map)

    # Filter for households with at least 5 individuals (to ensure robustness, though question implies household level)
    # Actually, the question asks for "households with a recorded 'HHM owns living house?'".
    # The column ah03a is at the individual level (ls). We need to aggregate to household level.
    # A household has a recorded value if ANY individual in that household has a non-NaN value for ah03a.
    # Or perhaps we count the number of individuals who own a living house?
    # "number of households with a recorded 'HHM owns living house?'" -> This phrasing is slightly ambiguous.
    # Interpretation 1: Count households where at least one person answered 'Yes' (1) to ah03a.
    # Interpretation 2: Count the number of 'Yes' responses across all individuals in the household.
    # Given "number of households with a recorded...", it likely means the count of households where the attribute is present/positive.
    # However, the next part asks for "average Age Interviewed of households". This confirms we are aggregating to household level.
    # Let's assume we count the number of individuals in the household who own a living house (ah03a == 1).
    # If a household has 0, it doesn't have a recorded "Yes". If >0, it does.
    # But the metric requested is "highest number of households with a recorded...". This usually implies a binary flag per household.
    # Let's re-read: "highest number of households with a recorded 'HHM owns living house?'".
    # This could mean: For each state, count how many households have at least one 'Yes'.
    # Let's try that.

    # Step 1: Identify households with at least one 'Yes' for ah03a
    # ah03a is 1 (Yes), 3 (No), or NaN.
    # We want households where max(ah03a) == 1 (since 1 > 3 is false, but 1 != 3 and 1 != NaN).
    # Actually, simply checking if any value is 1.
    
    # Group by folio to get household level stats
    # We need:
    # 1. State (from portad)
    # 2. Count of households with at least one 'Yes' in ah03a (let's call this 'households_with_house')
    # 3. Total number of households in that state (to filter >= 5)
    # 4. Average age of households in that state (average of 'edad' per unique folio)

    # First, calculate household level features
    df_hh = df_merged.groupby("folio").agg({
        "edad": "first", # Age is per individual, but usually one per household in this context? 
                        # Wait, portad has one row per individual. A household can have multiple individuals.
                        # "average Age Interviewed of households" -> Average of the ages of the individuals in that household?
                        # Or average of the household ages? Since age is individual, we average the ages of members.
        "ent": "first",
        "ah03a": "max"   # If max is 1, then at least one person owns a house.
    }).reset_index()

    # Filter out households where no one owns a living house (max ah03a is 3 or NaN)
    # Note: max of [3, 3] is 3. max of [1, 3] is 3. max of [1, 1] is 1.
    # So if max(ah03a) == 1, then there is at least one 'Yes'.
    df_hh = df_hh[df_hh["ah03a"] == 1]

    # Now group by state to get the counts and averages
    # We need:
    # - State
    # - Count of households (where ah03a was recorded as Yes) -> len
    # - Total households in state (for filtering) -> We need to calculate this from the original data
    # - Average age of households -> mean of 'edad' for those households

    # Let's calculate total households per state first
    total_hh_per_state = df_portad.groupby("ent").size().reset_index(name="total_hh")
    total_hh_per_state["state_name"] = total_hh_per_state["ent"].map(state_map)

    # Merge total counts
    df_hh = df_hh.merge(total_hh_per_state, left_on="ent", right_on="ent", how="left")
    df_hh = df_hh.drop(columns=["ent"]) # Remove redundant ent column

    # Rename columns for clarity
    df_hh = df_hh.rename(columns={
        "ah03a": "has_house", # Binary indicator (1 if yes, 0 otherwise, but we filtered to 1)
        "edad": "avg_age_hh", # This is actually the average age of individuals in the household? 
                              # No, the groupby above took 'first' for edad. That's wrong for average.
                              # We need to average the ages of all individuals in the household.
    })

    # Recalculate correctly
    # Group by folio to get household stats
    # 1. Count individuals with ah03a == 1
    # 2. Sum of ages (to average later)
    # 3. Count of individuals (to average ages)
    
    df_hh_stats = df_merged.groupby("folio").agg({
        "ah03a": lambda x: (x == 1).sum(), # Count of individuals owning house
        "edad": "sum",
        "edad_count": "count" # Helper to count individuals
    }).reset_index()
    
    # We also need the state for each household
    df_hh_stats = df_hh_stats.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    df_hh_stats["state_name"] = df_hh_stats["ent"].map(state_map)
    df_hh_stats = df_hh_stats.drop(columns=["ent"])

    # Calculate household level metrics
    # A household has a "recorded" house if count > 0.
    # We need the number of such households per state.
    # And the average age of these households.
    
    # Filter households with at least one owner
    df_hh_valid = df_hh_stats[df_hh_stats["ah03a"] > 0]
    
    # Calculate average age per household
    df_hh_valid["avg_age"] = df_hh_valid["edad"] / df_hh_valid["edad_count"]
    
    # Group by state_name
    result = df_hh_valid.groupby("state_name").agg({
        "ah03a": "sum", # Number of households with at least one owner
        "avg_age": "mean" # Average age of these households
    }).reset_index()
    
    # Rename columns
    result = result.rename(columns={"ah03a": "num_households_with_house"})
    
    # We also need the total number of households in the state to filter >= 5
    # We already have total_hh_per_state. Let's merge it back.
    result = result.merge(total_hh_per_state[["state_name", "total_hh"]], on="state_name", how="left")
    
    # Filter states with at least 5 households (total households in the state)
    # "at least 5 households" usually refers to the population of the group being analyzed.
    # Does it mean "at least 5 households with a recorded house" or "at least 5 total households in the state"?
    # "Which 5 values of 'State' with at least 5 households..." -> Likely total households in the state.
    result = result[result["total_hh"] >= 5]
    
    # Sort by num_households_with_house descending
    result = result.sort_values(by="num_households_with_house", ascending=False)
    
    # Select top 5
    result = result.head(5)
    
    # Select required columns
    final_cols = ["state_name", "num_households_with_house", "total_hh", "avg_age"]
    result = result[final_cols]
    
    # Reorder columns to match request: State, number (households with house), number (total households), avg age
    # The request asks: "Which 5 values of 'State' ... have the highest number of households with a recorded ...? For each, also give that number, and the number of households and average 'Age Interviewed'..."
    # So: State, Count(Yes), Count(Total), Avg(Age)
    
    # Ensure column names are clean
    result.columns = ["State", "Households_with_house", "Total_Households", "Average_Age"]
    
    return result