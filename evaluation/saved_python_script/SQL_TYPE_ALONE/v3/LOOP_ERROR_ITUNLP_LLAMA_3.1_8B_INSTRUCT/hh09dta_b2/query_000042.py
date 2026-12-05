import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_inr"]
    df_crh = tables["ii_crh"]
    
    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_in_value = df_in[df_in["crh02_1"] == 1]
    
    # Filter households whose "Last 12 months money value in pesos owed credit/loans" is greater than the average "Value money paid in pesos last 12 months"
    # (computed over all households whose "How much money has the household paid in the last 12 months" is "Value"; ignoring missing values)
    avg_crh03_2 = df_crh[df_crh["crh03_1"] == 2]["crh03_2"].dropna().mean()  # Corrected the column name to 'crh03_1' instead of 'crh02_1'
    df_in_value_filtered = df_in_value[df_in_value["crh02_2"] > avg_crh03_2]
    
    # Get the top 5 households with the highest "Last 12 months money value in pesos owed credit/loans"
    top_5 = df_in_value_filtered.nlargest(5, "crh02_2")[["folio", "crh02_1", "crh02_2", "crh03_1", "crh03_2"]]
    
    return top_5