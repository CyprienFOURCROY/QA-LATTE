import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Load the tables
    portad = tables["ii_portad"]
    inr = tables["ii_inr"]
    
    # Filter for households where "Last 12 months HHM produce/sell dairy food" is "Yes"
    # Column inr02a corresponds to dairy food production/selling
    # According to metadata, inr02a values: 1 = Yes, 3 = No
    dairy_yes = inr[inr["inr02a"] == 1]
    
    # Merge with portad to get state (ent) and folio for grouping
    merged = pd.merge(portad, dairy_yes, on="folio", how="inner")
    
    # Group by state (ent) and count households
    result = merged.groupby("ent").size().reset_index(name="count")
    
    # Sort by count descending to get highest number first
    result = result.sort_values("count", ascending=False)
    
    # Convert to the required format: columns "State" and "Number"
    result = result.rename(columns={"ent": "State"})
    
    # Ensure State values are strings as per original (they are integers in the schema but we can keep as is)
    # The problem asks for the value of "State" occurring among these households.
    # We'll output the integer value.
    return result