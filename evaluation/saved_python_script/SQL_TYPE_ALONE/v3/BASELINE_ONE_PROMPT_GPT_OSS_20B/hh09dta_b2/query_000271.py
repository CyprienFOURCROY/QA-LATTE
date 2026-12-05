import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # States with average age > 45
    avg_age_by_state = df_portad.groupby("ent")["edad"].mean()
    states_above_45 = avg_age_by_state[avg_age_by_state > 45].index.tolist()
    
    # Merge households with non-ag business info
    df_merged = df_portad.merge(df_nna, on="folio", how="inner")
    
    # Filter households in selected states and with Yes for non-ag business
    df_filtered = df_merged[
        (df_merged["ent"].isin(states_above_45)) &
        (df_merged["nna01"] == 1)
    ]
    
    # Count households per state
    counts = df_filtered.groupby("ent").size().reset_index(name="count")
    
    # Get top 5 states by count
    top5 = counts.sort_values("count", ascending=False).head(5).reset_index(drop=True)
    
    return top5