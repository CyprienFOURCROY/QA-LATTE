import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df = df_portad.merge(df_se[['folio', 'se01b']], on='folio', how='inner')
    df = df[df['se01b'] == 1]
    result = (
        df.groupby('ent')
          .agg(average_age=('edad', 'mean'), count=('folio', 'count'))
          .reset_index()
    )
    result = result[result['count'] > 50]
    result = result.sort_values('average_age', ascending=False)
    return result[['ent', 'average_age', 'count']]