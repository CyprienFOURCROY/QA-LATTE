import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Identify households where "Last 12 months received Liconsa Milk?" is "Yes"
    # Column: in03a
    households_with_milk = df_in[df_in['in03a'] == 1.0]['folio'].tolist()
    
    # Identify households where "Last 12 months received Liconsa Milk?" is "No"
    # Column: in03a
    households_without_milk = df_in[df_in['in03a'] == 3.0]['folio'].tolist()
    
    # Calculate average "Amount received directly Other Government Program" for households without milk
    # Column: in02a10
    # Ignore missing values (NaN)
    avg_other_gov_prog = df_in[df_in['folio'].isin(households_without_milk)]['in02a10'].dropna().mean()
    
    # Filter households with milk and where amount > average
    # We need to handle the case where avg_other_gov_prog might be NaN if all values are missing
    if pd.isna(avg_other_gov_prog):
        return pd.DataFrame(columns=["Household ID", "Amount received directly Other Government Program"])
    
    filtered_df = df_in[
        (df_in['folio'].isin(households_with_milk)) & 
        (df_in['in02a10'] > avg_other_gov_prog) &
        (~df_in['in02a10'].isna())
    ].copy()
    
    # Sort by amount descending and take top 5
    result = filtered_df.nlargest(5, 'in02a10')[['folio', 'in02a10']]
    
    # Rename columns
    result.columns = ["Household ID", "Amount received directly Other Government Program"]
    
    return result