import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge tables on 'folio'
    merged = pd.merge(df_portad, df_vlh, on="folio", how="inner")

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_mask = merged["vlh04"].isin([3, 4])
    unsafe_households = merged[unsafe_mask]

    # Group by 'ent' (State) and count households
    state_counts = unsafe_households["ent"].value_counts().reset_index()
    state_counts.columns = ["State", "HouseholdCount"]

    # Get top 5 states by household count
    top_5_states = state_counts.head(5)

    # For each state, find max "Total times entered rob house/business/parcel" (vlh18a)
    result = []
    for _, row in top_5_states.iterrows():
        state = row["State"]
        state_data = unsafe_households[unsafe_households["ent"] == state]
        max_rob = state_data["vlh18a"].max()
        result.append({
            "State": state,
            "HouseholdCount": row["HouseholdCount"],
            "MaxTotalRobberies": max_rob if not pd.isna(max_rob) else None
        })

    return pd.DataFrame(result)