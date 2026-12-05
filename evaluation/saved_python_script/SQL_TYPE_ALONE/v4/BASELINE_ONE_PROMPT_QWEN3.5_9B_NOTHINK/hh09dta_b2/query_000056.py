import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]
    df_inr = tables["ii_inr"]

    # Filter households where "Last 12 months HHM produce/sell egg" is "Yes"
    # Column: inr02d
    mask_egg = df_inr["inr02d"] == 1.0
    df_filtered = df_inr[mask_egg].copy()

    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }

    # Merge with portad to get state
    df_merged = df_filtered.merge(df_portad, on="folio")
    df_merged["state_name"] = df_merged["ent"].map(state_map)

    # Filter for "How much money has the household paid in the last 12 months" having an answer recorded
    # Column: crh03_1. Answer recorded means not NaN and not 8 (DK) and not 2 (Did not pay anything)
    # Based on metadata: 1: Value, 2: Did not pay, 3: Do not have debts, 8: DK.
    # "Answer recorded" usually implies a specific value was given (1 or 3).
    # We exclude NaN and 8.
    mask_paid = df_merged["crh03_1"].notna() & (df_merged["crh03_1"] != 8.0)
    df_paid = df_merged[mask_paid].copy()

    # Merge with se to get "Borrowed helped HH events"
    # Column: se05_1a. Values: 1: Borrowed, 9: No measure, 98: DK.
    # We just need the count of households with an answer recorded.
    # "Answer recorded" implies not NaN and not 98 (DK).
    df_final = df_paid.merge(df_se, on="folio")

    # Count households with answer recorded for "Borrowed helped HH events"
    # se05_1a != NaN and se05_1a != 98
    mask_borrowed = df_final["se05_1a"].notna() & (df_final["se05_1a"] != 98.0)
    df_final["has_borrowed_answer"] = mask_borrowed

    # Group by state_name
    # We need:
    # 1. State name
    # 2. Number of these households (count of filtered egg households)
    # 3. Number of these households with an answer recorded to "How much money..." (count of paid)
    # 4. Number of these households with an answer recorded to "Borrowed helped..." (count of borrowed)
    # 5. The 5 states with the highest number of these households (count of paid)

    agg_df = df_final.groupby("state_name").agg(
        total_households=("folio", "count"),
        households_with_paid_answer=("folio", "count"),
        households_with_borrowed_answer=("folio", "count")
    ).reset_index()

    # Sort by households_with_paid_answer descending and take top 5
    top5 = agg_df.sort_values(by="households_with_paid_answer", ascending=False).head(5)

    # Select columns and rename for clarity if needed, but the prompt asks for specific metrics
    # "Which 5 values of 'State' ... have the highest number of these households with an answer recorded to 'How much money...'"
    # So the primary sort key is households_with_paid_answer.
    # The output should include: State, number of these households (total), number with paid answer, number with borrowed answer.

    result = top5[["state_name", "total_households", "households_with_paid_answer", "households_with_borrowed_answer"]]
    result.columns = ["State", "Total_Households", "Households_with_Paid_Answer", "Households_with_Borrowed_Answer"]

    return result