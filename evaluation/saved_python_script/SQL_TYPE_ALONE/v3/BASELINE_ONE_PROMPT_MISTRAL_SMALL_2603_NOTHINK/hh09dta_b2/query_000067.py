import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]

    # Merge portad with se on folio to get se05_1a (Borrowed helped HH events)
    merged = pd.merge(df_portad, df_se, on="folio", how="inner")

    # Filter households where se05_1a == 1 (Borrowed)
    borrowed_hh = merged[merged["se05_1a"] == 1.0]

    # Calculate average age of interviewed in borrowed households
    avg_age = borrowed_hh["edad"].mean()

    # Filter households where edad > avg_age
    filtered_hh = merged[merged["edad"] > avg_age]

    # Count households by state (ent)
    state_counts = filtered_hh["ent"].value_counts().reset_index()
    state_counts.columns = ["State", "Count"]

    # Get top 5 states by count
    top5_states = state_counts.head(5)

    return top5_states