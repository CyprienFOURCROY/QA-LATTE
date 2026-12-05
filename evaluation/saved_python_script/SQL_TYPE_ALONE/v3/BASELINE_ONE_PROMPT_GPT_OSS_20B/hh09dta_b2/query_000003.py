import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_inr = tables["ii_inr"]
    
    # Merge non-ag business and dairy production tables on household ID
    df = df_nna.merge(df_inr, on="folio", how="inner")
    
    # Filter households where non-ag business is Yes (1) and dairy production is Yes (1)
    df = df[(df["nna01"] == 1) & (df["inr02a"] == 1)]
    
    # Keep unique households
    df = df[['folio']].drop_duplicates()
    
    # Merge with portad to get age and state
    df = df.merge(df_portad[['folio', 'ent', 'edad']], on='folio', how='inner')
    
    # Compute average age per state
    state_avg = (
        df.groupby('ent', as_index=False)['edad']
        .mean()
        .rename(columns={'edad': 'average_age'})
    )
    
    # Overall average age of these households
    overall_avg = state_avg['average_age'].mean()
    
    # Select states with average age greater than overall average
    state_avg = state_avg[state_avg['average_age'] > overall_avg]
    
    # Get top 10 states by average age
    result = (
        state_avg.sort_values('average_age', ascending=False)
        .head(10)
        .reset_index(drop=True)
    )
    
    return result[['ent', 'average_age']]