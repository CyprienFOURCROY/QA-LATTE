import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]
    
    # Filter rows where "Last 12 months money owed credit/loans" is "Value" and 
    # "Last 5 years HH: disease/accident/hospital HHM?" is "Yes"
    filtered_df = df_crh[(df_crh["crh02_1"] == 1) & (df_crh["crh02_2"] != 8) & 
                         (df_se["se01b"] == 1)]
    
    # Group by "folio" and calculate the average of "Age Interviewed"
    avg_age = filtered_df.groupby("folio")["crh02_2"].mean().reset_index()
    
    # Merge the average age with the original "ii_portad" table
    result = pd.merge(avg_age, tables["ii_portad"], on="folio")
    
    # Return the average age
    return pd.DataFrame({"average_age": result.groupby("folio")["crh02_2"].mean()})