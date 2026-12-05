import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    # Map state code 20 to "Oaxaca"
    oaxaca_mask = (df_portad["ent"] == 20)

    # Filter for "Amount received directly Other Government Program" > 0
    # Column: in02a10
    gov_prog_mask = (df_in["in02a10"] > 0)

    # Filter for "Which type of institution HHM have savings: Bank" == "Bank"
    # Column: crh01_1b (value 2)
    bank_savings_mask = (df_crh["crh01_1b"] == 2)

    # Filter for "Last 12 months money owed credit/loans" == "Value"
    # Column: crh02_1 (value 1)
    debt_value_mask = (df_crh["crh02_1"] == 1)

    # Combine all masks
    combined_mask = oaxaca_mask & gov_prog_mask & bank_savings_mask & debt_value_mask

    # Merge tables on 'folio'
    # Start with portad
    merged = df_portad[combined_mask].copy()
    
    # Merge with ii_in
    merged = merged.merge(df_in[gov_prog_mask], on="folio", how="inner")
    
    # Merge with ii_crh
    merged = merged.merge(df_crh[bank_savings_mask & debt_value_mask], on="folio", how="inner")

    # Calculate average age
    avg_age = merged["edad"].mean()

    return pd.DataFrame({"average_age": [avg_age]})