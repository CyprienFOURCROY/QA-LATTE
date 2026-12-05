import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households that feel safe at home and have incurred debts in the last 12 months
    safe_households = df_portad[df_portad['rel'] == 20.0]
    debt_households = df_crh[df_crh['crh02_1'] == 1.0]
    
    # Merge the filtered DataFrames on 'folio'
    merged_df = pd.merge(safe_households, debt_households, on='folio')
    
    # Further filter households that feel very safe or safe
    safe_conditions = merged_df['vlh04'].isin([1.0, 2.0])
    filtered_df = merged_df[safe_conditions]
    
    # Calculate the average total debts + interests per state
    result = filtered_df.groupby('ent')['crh04_2'].mean().reset_index()
    
    # Sort by average total debts + interests in descending order
    result = result.sort_values(by='crh04_2', ascending=False)
    
    # Get the top 5 states
    top_5_states = result.head(5)
    
    return top_5_states.rename(columns={'ent': 'state', 'crh04_2': 'average_total_debts'})