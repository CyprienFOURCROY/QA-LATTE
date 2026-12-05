import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Compute average age per household
    df_age = df_portad.groupby('folio')['edad'].mean().rename('avg_age')
    
    # Get state per household
    df_state = df_portad[['folio', 'ent']].drop_duplicates()
    
    # Determine if household has a recorded living house (ah03a == 1)
    has_house_series = df_ah.groupby('folio')['ah03a'].apply(lambda x: (x == 1).any()).rename('has_house')
    
    # Merge household-level information
    df_household = df_state.join(df_age).join(has_house_series)
    
    # Aggregate by state
    agg = (
        df_household
        .groupby('ent')
        .agg(
            Total_households=('folio', 'size'),
            Households_with_house=('has_house', 'sum'),
            Average_age=('avg_age', 'mean')
        )
        .reset_index()
    )
    
    # Filter states with at least 5 households
    agg = agg[agg['Total_households'] >= 5]
    
    # Select top 5 states by number of households with a living house
    agg = agg.sort_values('Households_with_house', ascending=False).head(5)
    
    # Rename columns for clarity
    agg = agg.rename(columns={'ent': 'State'})
    
    return agg[['State', 'Households_with_house', 'Total_households', 'Average_age']]