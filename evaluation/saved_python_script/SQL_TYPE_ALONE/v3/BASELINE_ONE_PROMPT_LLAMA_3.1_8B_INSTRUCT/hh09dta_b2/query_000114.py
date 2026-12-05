import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    
    # Filter households whose "Amount received directly Other Government Program" is greater than 0
    filtered_df = df_in[df_in["in02a10"] > 0]
    
    # Group by "State" and calculate the average of "Amount received directly Other Government Program"
    avg_program = filtered_df.groupby("in03a")["in02a10"].mean().reset_index()
    
    # Sort the average values in descending order and select the top 5
    top_5 = avg_program.sort_values(by="in02a10", ascending=False).head(5)
    
    return top_5