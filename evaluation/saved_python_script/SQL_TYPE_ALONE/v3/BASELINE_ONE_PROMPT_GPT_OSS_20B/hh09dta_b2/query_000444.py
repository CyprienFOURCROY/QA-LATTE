import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    
    # Compute mean wash machine/stove value per household (ignoring NaNs)
    household_mean = df_ah.groupby('folio', as_index=False)['ah04f_2'].mean()
    
    # Get state per household
    household_state = df_portad[['folio', 'ent']].drop_duplicates()
    
    # Merge household mean with state
    merged = household_mean.merge(household_state, on='folio', how='inner')
    
    # Aggregate by state: average of household means and count of households
    state_stats = merged.groupby('ent', as_index=False).agg(
        average_value=('ah04f_2', 'mean'),
        household_count=('folio', 'count')
    )
    
    # Get top 5 states by average_value
    top5 = state_stats.sort_values('average_value', ascending=False).head(5)
    
    # Rename columns for clarity
    top5 = top5.rename(columns={'ent': 'State'})
    
    return top5