import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter out rows where either column is missing
    df_portad_filtered = df_portad.dropna(subset=["edad"])
    df_crh_filtered = df_crh.dropna(subset=["crh02_1", "crh02_2"])
    
    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_portad_filtered, df_crh_filtered, on="folio")
    
    # Filter for households with "Last 5 years HH: lost viv/neg natural disaster" as "Yes"
    # and "Last 12 months money owed credit/loans" as "Value"
    filtered_df = merged_df[
        (merged_df["se01d"] == 1) & 
        (merged_df["crh02_1"] == 1)
    ]
    
    # Group by the combination of the two columns and calculate the required statistics
    result = filtered_df.groupby(["se01d", "crh02_1"]).agg({
        "edad": ["mean", "count"]
    }).reset_index()
    
    # Rename columns for clarity
    result.columns = ["lost_viv_neg_disaster", "owed_credit_loans", "average_age", "number_of_households"]
    
    return result