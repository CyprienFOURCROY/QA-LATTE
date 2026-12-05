import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_se = tables["ii_se"]
    
    # Merge tables on 'folio'
    df = df_nna.merge(df_se, on='folio', how='inner')
    df = df.merge(df_portad[['folio', 'ent', 'edad']], on='folio', how='inner')
    
    # Filter households with non-ag business and lost viv/neg natural disaster
    df_filtered = df[(df['nna01'] == 1) & (df['se01d'] == 1)]
    
    # Group by state, compute average age and count
    result = (
        df_filtered
        .groupby('ent')
        .agg(average_age=('edad', 'mean'), count=('folio', 'count'))
        .reset_index()
    )
    
    # Keep states with at least 5 households
    result = result[result['count'] >= 5]
    
    # Sort by average age descending and take top 5
    result = result.sort_values('average_age', ascending=False).head(5)
    
    # Rename column 'ent' to 'State'
    result = result.rename(columns={'ent': 'State'})
    
    return result[['State', 'average_age', 'count']]