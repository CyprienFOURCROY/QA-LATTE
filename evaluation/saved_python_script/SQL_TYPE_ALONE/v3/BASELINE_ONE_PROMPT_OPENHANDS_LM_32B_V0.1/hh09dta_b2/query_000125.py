import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Load the tables
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]
    df_nna = tables["ii_nna"]
    
    # Filter households that own/share non-ag business
    df_nna_filtered = df_nna[df_nna["nna01"] == 1]
    
    # Merge with portad to get age interviewed
    merged_df = df_nna_filtered.merge(df_portad, on=["folio"], how="left")
    
    # Merge with ah to get value electronic device
    merged_df = merged_df.merge(df_ah, on=["folio"], how="left")
    
    # Merge with inr to get quantity sold: dairy products
    merged_df = merged_df.merge(df_inr, on=["folio"], how="left")
    
    # Fill missing values with 0
    merged_df["ah04e_2"] = merged_df["ah04e_2"].fillna(0)
    merged_df["inr03a"] = merged_df["inr03a"].fillna(0)
    merged_df["nna02"] = merged_df["nna02"].fillna(0)
    
    # Select required columns
    result_df = merged_df[["folio", "edad", "ah04e_2", "inr03a", "nna02"]]
    
    # Rename columns for clarity
    result_df.columns = ["Household ID", "Age Interviewed", "Value electronic device", 
                        "Quantity sold: dairy products", "Number non-ag business"]
    
    return result_df