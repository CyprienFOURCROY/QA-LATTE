import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]
    
    df = df_portad.merge(df_inr, on=['folio', 'ls'], how='inner') \
                  .merge(df_ah, on=['folio', 'ls'], how='inner')
    
    df_filtered = df[(df['rel'] == 20) & (df['inr02a'] == 1) & (df['ah03a'] == 1)]
    
    result = (
        df_filtered
        .groupby('ent')
        .agg(avg_age=('edad', 'mean'), count=('edad', 'count'))
        .reset_index()
        .query('count >= 5')
        .sort_values('avg_age', ascending=False)
        .head(5)
        .rename(columns={'ent': 'State', 'avg_age': 'Average_Age', 'count': 'Household_Count'})
    )
    
    return result[['State', 'Average_Age', 'Household_Count']]