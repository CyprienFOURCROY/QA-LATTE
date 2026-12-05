import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df = df_portad.merge(df_se[['folio', 'se05_1a']], on='folio', how='inner')
    borrowed = df[df['se05_1a'] == 1]
    avg_age = borrowed['edad'].mean()
    filtered = df[df['edad'] > avg_age]
    result = filtered.groupby('ent').size().reset_index(name='count')
    result = result.sort_values('count', ascending=False).head(5)
    return result