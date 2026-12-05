import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_inr"]
    df_crh = tables["ii_crh"]
    
    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_in_value = df_in[df_in["crh02_1"] == 1]
    
    # Filter households whose "Last 12 months money value in pesos owed credit/loans" is greater than the average "Value money paid in pesos last 12 months"
    avg_crh03_2 = df_crh[df_crh["crh03_1"] == 1]["crh03_2"].mean()
    df_in_value_filtered = df_in_value[df_in_value["crh02_2"] > avg_crh03_2]
    
    # Filter households whose "How much money has the household paid in the last 12 months" is "Value"
    df_crh_value = df_crh[df_crh["crh03_1"] == 1]
    
    # Merge the two DataFrames on "Household ID"
    df_merge = pd.merge(df_in_value_filtered, df_crh_value, on="folio")
    
    # Sort the DataFrame by "Last 12 months money value in pesos owed credit/loans" in descending order
    df_sorted = df_merge.sort_values(by="crh02_2", ascending=False)
    
    # Select the top 5 households
    df_top_5 = df_sorted.head(5)
    
    # Select the required columns
    df_result = df_top_5[["folio", "crh02_1", "crh02_2", "crh03_1", "crh03_2"]]
    
    return df_result