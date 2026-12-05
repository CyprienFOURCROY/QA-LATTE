import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]

    # Merge all three tables on 'folio'
    df = df_portad.merge(df_inr, on="folio", how="inner").merge(df_vlh, on="folio", how="inner")

    # Apply filters:
    # "Last 12 months HHM produce/sell fattening animals" is "No" => inr02j == 3
    # "House wire/sting/grating/colter?" is "No" => vlh07a == 3
    # "Since what year lives in house?" is "Yes" => vlh02_1 == 1
    # "Age Interviewed" is at least 30 => edad >= 30

    mask = (
        (df["inr02j"] == 3)
        & (df["vlh07a"] == 3)
        & (df["vlh02_1"] == 1)
        & (df["edad"] >= 30)
    )

    df_filtered = df[mask]

    # Group by 'ent' (State), count number of such households
    state_counts = df_filtered.groupby("ent").size()

    # Compute average across values of State occurring among these households
    avg_count = state_counts.mean()

    # Select states with count > average
    above_avg_states = state_counts[state_counts > avg_count]

    # Get top 5 states by count
    top5 = above_avg_states.sort_values(ascending=False).head(5)

    # Return as DataFrame with columns: "State", "num_households"
    return pd.DataFrame({
        "State": top5.index.astype(int),
        "num_households": top5.values
    }).reset_index(drop=True)