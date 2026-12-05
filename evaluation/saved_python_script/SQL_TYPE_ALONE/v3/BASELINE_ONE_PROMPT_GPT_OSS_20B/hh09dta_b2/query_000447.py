import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]
    merged = df_vlh.merge(df_su[['folio', 'su01']], on='folio', how='inner')
    avg_no = merged.loc[merged['su01'] == 3, 'vlh18a'].mean()
    result = merged.loc[
        (merged['vlh18a'] > 0) &
        (merged['su01'] == 1) &
        (merged['vlh18a'] > avg_no),
        ['folio', 'vlh18a']
    ].sort_values(by='vlh18a', ascending=False).reset_index(drop=True)
    return result