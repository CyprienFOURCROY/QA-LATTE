import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    # Filter households where honey production/selling is "Yes" (1)
    # inr02i corresponds to "Last 12 months HHM produce/sell honey"
    mask_honey = df_inr["inr02i"] == 1.0

    # Filter households where "Total debts + interests" is "Value" (1)
    # crh04_1 corresponds to "Total debts + interests"
    mask_debt_value = df_crh["crh04_1"] == 1.0

    # Merge the tables on 'folio'
    df_merged = df_portad.merge(df_inr, on="folio", how="inner")
    df_merged = df_merged.merge(df_crh, on="folio", how="inner")

    # Apply both filters
    df_filtered = df_merged[mask_honey & mask_debt_value]

    # Map 'ent' (State) to names for clarity, though we just need the values
    # The question asks for "Which 5 values of 'State'", implying the numeric codes or names.
    # Given the sample shows numeric codes (20.0), we will use the numeric codes.
    # However, usually "values" in such contexts might refer to the labels.
    # Let's look at the metadata: "Possible values: - 20: Oaxaca".
    # The column 'ent' stores float32 (20.0).
    # We will group by 'ent' and calculate the mean of 'crh04_2'.

    # Calculate average of 'crh04_2' (Value pesos total debts + interests) per state
    # Ignore missing values (NaN) by default in mean()
    avg_debt_by_state = df_filtered.groupby("ent")["crh04_2"].mean().reset_index()
    avg_debt_by_state.columns = ["ent", "avg_debt"]

    # Sort by average debt descending and take top 5
    top_5 = avg_debt_by_state.sort_values("avg_debt", ascending=False).head(5)

    # Format the output: The question asks for "Which 5 values of 'State'".
    # We should return the state identifier (ent) and the average.
    # Since 'ent' is float in the schema, we keep it as is or convert to int if needed.
    # The sample shows 20.0. We will return the float value as stored.
    
    # Ensure the result is a DataFrame with clear column names
    result = top_5.rename(columns={"ent": "State", "avg_debt": "average_value_pesos_total_debts_interests"})

    return result