import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter households whose "State" is "Oaxaca" and whose "HHM owns/shares non-ag business" is "Yes"
    filtered_df = df_portad.merge(df_nna, on="folio")
    filtered_df = filtered_df[(filtered_df["ent"] == 20) & (filtered_df["nna01"] == 1)]
    
    # Group by "State" and calculate the average "Age Interviewed" for each group
    avg_age_per_state = filtered_df.groupby("ent")["edad"].mean().reset_index()
    
    # Sort the result by the average "Age Interviewed" in descending order
    avg_age_per_state = avg_age_per_state.sort_values(by="edad", ascending=False)
    
    return avg_age_per_state