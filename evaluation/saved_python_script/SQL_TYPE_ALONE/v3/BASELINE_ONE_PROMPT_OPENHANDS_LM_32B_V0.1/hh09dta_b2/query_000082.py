import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter households that own/share non-ag business
    yes_business = df_nna[df_nna["nna01"] == 1]
    
    # Filter households that do not own/share non-ag business
    no_business = df_nna[df_nna["nna01"] == 2]
    
    # Merge with portad to get age information
    no_business_with_age = pd.merge(no_business, df_portad, on="folio")
    
    # Calculate average age for households without non-ag business
    avg_age_no_business = no_business_with_age["edad"].mean()
    
    # Merge households with business with portad to get age information
    yes_business_with_age = pd.merge(yes_business, df_portad, on="folio")
    
    # Filter households with business where age is greater than average age of households without business
    result = yes_business_with_age[yes_business_with_age["edad"] > avg_age_no_business]
    
    # Select required columns
    result = result[["folio", "edad", "nna01"]]
    
    # Rename nna01 column to match the question's requirement
    result = result.rename(columns={"nna01": "HHM owns/shares non-ag business"})
    
    return result