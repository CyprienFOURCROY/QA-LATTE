import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]
    
    # Filter rows where "Last 12 months money owed credit/loans" is "Value" and 
    # "Last 5 years HH: disease/accident/hospital HHM?" is "Yes"
    filtered_df = df_crh[(df_crh["crh02_1"] == 1) & (df_crh["crh02_2"] != 8) & 
                         (df_se["se01b"] == 1)]
    
    # Merge the two DataFrames on "folio"
    merged_df = pd.merge(filtered_df, df_se, on="folio")
    
    # Calculate the average of "Age Interviewed"
    avg_age = merged_df["crh02_2"].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})