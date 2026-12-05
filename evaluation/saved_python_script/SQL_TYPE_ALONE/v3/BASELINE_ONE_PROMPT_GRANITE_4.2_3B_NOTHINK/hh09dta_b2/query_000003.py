import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Load the tables
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]
    
    # Filter households where HHM owns/shares non-ag business is "Yes"
    # and Last 12 months HHM produce/sell dairy food is "Yes"
    # We need to join the tables on 'folio'
    # From ii_nna: nna01 = 1 means Yes
    # From ii_inr: inr02a = 1 means Yes
    # From ii_ah: we don't have direct filter for dairy food, but we can use inr02a from inr table
    # So we join ii_nna, ii_inr, ii_portad
    
    # Create a mask for ii_nna where nna01 == 1
    mask_nna = df_nna["nna01"] == 1
    
    # Create a mask for ii_inr where inr02a == 1
    mask_inr = df_inr["inr02a"] == 1
    
    # Combine masks
    mask = mask_nna & mask_inr
    
    # Filter the inr table
    df_inr_filtered = df_inr[mask]
    
    # Join with ii_nna and ii_portad on folio
    df_joined = df_portad[mask_nna].merge(df_inr_filtered, on="folio", how="inner")
    
    # Now we have households that satisfy both conditions
    
    # Compute average Age Interviewed over all these households
    avg_age_all = df_joined["edad"].mean()
    
    # Group by state (column "ent") and compute average age per state
    df_joined["state"] = df_joined["ent"]
    grouped = df_joined.groupby("state")["edad"].mean().reset_index()
    grouped.columns = ["state", "avg_age"]
    
    # Filter states where avg_age > avg_age_all
    filtered_states = grouped[grouped["avg_age"] > avg_age_all]
    
    # Sort by avg_age descending to get highest average age first
    filtered_states = filtered_states.sort_values("avg_age", ascending=False)
    
    # Take the top 10 states
    top10 = filtered_states.head(10)
    
    # Prepare result DataFrame with required columns: state and average_age
    result = top10[["state", "avg_age"]].copy()
    result.columns = ["State", "average_age"]
    
    return result