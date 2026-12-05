import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter households where "Value electronic device?" (ah04e_1) is "Yes" (1)
    # We group by folio to ensure we are looking at the household level
    # The condition is on ah04e_1 == 1.0
    households_with_electronics = df_ah[df_ah['ah04e_1'] == 1.0]
    
    # Get unique folios from these households
    valid_folios = households_with_electronics['folio'].unique()
    
    # Filter the portad table to only include these households
    # We need to aggregate by folio to get household-level stats (average age)
    # First, join with portad to get age and state
    df_merged = df_portad[df_portad['folio'].isin(valid_folios)].copy()
    
    # Group by folio and state to calculate average age and count
    # Note: 'ent' is the state column
    agg_df = df_merged.groupby(['folio', 'ent']).agg(
        avg_age=('edad', 'mean'),
        count=('edad', 'size')
    ).reset_index()
    
    # Filter for households with at least 50 records (individuals) in the portad table
    # The question asks for "at least 50 of these households", which implies 50 individuals per household
    agg_df = agg_df[agg_df['count'] >= 50]
    
    # Sort by average age descending
    agg_df = agg_df.sort_values('avg_age', ascending=False)
    
    # Select top 10
    top_10 = agg_df.head(10)
    
    # Rename columns to match expected output format if necessary, but standard is fine
    # Columns: ent (State), avg_age (average Age Interviewed), count (number of households/individuals)
    
    return top_10