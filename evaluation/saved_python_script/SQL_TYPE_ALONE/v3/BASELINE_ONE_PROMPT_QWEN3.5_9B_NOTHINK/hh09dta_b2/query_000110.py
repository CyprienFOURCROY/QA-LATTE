import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    # This corresponds to crh02_1 == 1.0
    mask = df_crh["crh02_1"] == 1.0
    df_filtered = df_crh[mask].copy()
    
    # Merge with portad to get 'ent' (State) and 'edad' (Age Interviewed)
    df_merged = df_filtered.merge(df_portad, on="folio", how="inner")
    
    # Filter out missing values for the target column (crh02_2)
    df_valid = df_merged.dropna(subset=["crh02_2"])
    
    if df_valid.empty:
        return pd.DataFrame(columns=["state", "avg_credit_value", "avg_age"])
    
    # Group by State ('ent')
    grouped = df_valid.groupby("ent")
    
    # Calculate averages
    results = []
    for state, group in grouped:
        avg_credit = group["crh02_2"].mean()
        avg_age = group["edad"].mean()
        results.append({
            "state": state,
            "avg_credit_value": avg_credit,
            "avg_age": avg_age
        })
    
    df_results = pd.DataFrame(results)
    
    # Sort by avg_credit_value descending and take top 5
    df_top5 = df_results.sort_values("avg_credit_value", ascending=False).head(5)
    
    # Rename columns to match expected output format if necessary, 
    # but the question asks for "State", "average ... money value", and "average Age Interviewed".
    # Let's ensure column names are descriptive.
    df_top5 = df_top5.rename(columns={
        "state": "State",
        "avg_credit_value": "average_last_12_months_money_value_in_pesos_owed_credit_loans",
        "avg_age": "average_age_interviewed"
    })
    
    return df_top5