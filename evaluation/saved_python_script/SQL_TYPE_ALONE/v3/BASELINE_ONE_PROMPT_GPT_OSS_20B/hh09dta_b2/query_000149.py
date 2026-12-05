import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df = df_portad.merge(df_vlh[['folio', 'vlh04', 'vlh18']], on='folio', how='inner')
    df = df[df['vlh04'].isin([3, 4])]
    result = (
        df.groupby('ent')
          .agg(Count=('folio', 'count'),
               Max_Total_Times_Entered_Rob=('vlh18', lambda x: x.max(skipna=True)))
          .reset_index()
          .rename(columns={'ent': 'State'})
          .sort_values('Count', ascending=False)
          .head(5)
    )
    return result