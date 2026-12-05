import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter households in Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]
    
    # Merge with nna table to get business ownership information
    merged_df = pd.merge(oaxaca_households, df_nna, on="folio")
    
    # Filter households that own/share non-ag business
    yes_business = merged_df[merged_df["nna01"] == 1]
    
    # Filter households that do not own/share non-ag business
    no_business = merged_df[merged_df["nna01"] == 2]
    
    # Calculate average age for households without non-ag business
    avg_age_no_business = no_business["edad"].mean()
    
    # Filter households with non-ag business and age greater than average age of those without
    result = yes_business[yes_business["edad"] > avg_age_no_business]
    
    # Select required columns
    result = result[["folio", "edad", "nna01"]]
    
    # Rename columns for clarity
    result = result.rename(columns={"nna01": "owns_non_ag_business"})
    
    return result