import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    
    # Filter households with Result Interview = 20
    filtered_df = df_portad[df_portad["rel"] == 20]
    
    # Group by State and calculate the average age
    result = filtered_df.groupby("ent")["edad"].mean().reset_index()
    
    # Rename columns for clarity
    result.columns = ["State", "Average_Age"]
    
    # Sort by Average_Age in descending order
    result = result.sort_values(by="Average_Age", ascending=False).reset_index(drop=True)
    
    return result