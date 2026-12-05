import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_su, on='folio', how='inner').merge(df_ah, on='folio', how='inner')
    
    # Filter households: State Oaxaca (ent==20), use plot (su01==1), no living house (ah03a==3)
    df_filtered = df[
        (df['ent'] == 20) &
        (df['su01'] == 1) &
        (df['ah03a'] == 3) &
        (df['ah03d'].notna())
    ]
    
    # Keep one row per household
    df_unique = df_filtered.drop_duplicates(subset='folio')
    
    # Group by motor vehicle ownership value
    result = (
        df_unique
        .groupby('ah03d')
        .agg(average_age=('edad', 'mean'), count=('folio', 'count'))
        .reset_index()
        .sort_values('average_age', ascending=False)
        .head(5)
    )
    
    return result[['ah03d', 'average_age', 'count']]