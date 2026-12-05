import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]
    
    # Filter households that received Liconsa Milk
    liconsa_milk_households = df_in[df_in["in03a"] == 1]["folio"].unique()
    
    # Filter households that own electronic devices
    electronic_device_values = df_ah[df_ah["ah04e_1"] == 1]
    
    # Replace missing values with 0
    electronic_device_values["ah04e_2"] = electronic_device_values["ah04e_2"].fillna(0)
    
    # Get the value of electronic devices for each household
    electronic_device_values = electronic_device_values[["folio", "ah04e_2"]]
    
    # Merge with the list of households that received Liconsa Milk
    result = electronic_device_values[electronic_device_values["folio"].isin(liconsa_milk_households)]
    
    # Sort by the value of electronic devices in descending order
    result = result.sort_values(by="ah04e_2", ascending=False)
    
    # Get the top 10 households
    top_10_households = result.head(10)["folio"].tolist()
    
    # Get all information for these households
    full_info = df_ah[df_ah["folio"].isin(top_10_households)]
    
    return full_info