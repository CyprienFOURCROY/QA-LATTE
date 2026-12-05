import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    
    # Filter households where "Borrowed helped HH events" is "Borrowed"
    borrowed_households = df_se[df_se["se05_1a"] == 1]
    
    # Get the average age of these households
    avg_age = df_portad.loc[borrowed_households.index, "edad"].mean()
    
    # Filter households where "Age Interviewed" is greater than the average age
    filtered_households = df_portad[df_portad["edad"] > avg_age]
    
    # Count the number of households per state
    state_counts = filtered_households["ent"].value_counts().head(5).reset_index()
    
    # Rename columns for clarity
    state_counts.columns = ["state", "count"]
    
    return state_counts