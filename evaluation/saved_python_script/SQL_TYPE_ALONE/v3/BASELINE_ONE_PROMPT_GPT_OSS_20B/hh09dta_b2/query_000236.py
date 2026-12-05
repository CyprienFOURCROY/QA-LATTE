import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Merge to get state information
    df = pd.merge(df_inr, df_portad[['folio', 'ent']], on='folio', how='inner')
    
    # Filter households that produce/sell dairy food in last 12 months
    df = df[df['inr02a'] == 1]
    
    # Count households per state
    state_counts = df.groupby('ent')['folio'].nunique()
    
    # Keep states with at least 15 households
    valid_states = state_counts[state_counts >= 15].index
    
    df = df[df['ent'].isin(valid_states)]
    
    # Merge with vlh to get total times robbed since 2005
    df = pd.merge(df, df_vlh[['folio', 'vlh18a']], on='folio', how='left')
    
    # Compute average and count per state
    avg_times = df.groupby('ent')['vlh18a'].mean()
    household_counts = df.groupby('ent')['folio'].nunique()
    
    # Prepare result DataFrame
    result = pd.DataFrame({
        'State': avg_times.index,
        'average_total_times': avg_times.values,
        'household_count': household_counts.loc[avg_times.index].values
    })
    
    # Sort by average descending and take top 5
    result = result.sort_values('average_total_times', ascending=False).head(5).reset_index(drop=True)
    
    return result