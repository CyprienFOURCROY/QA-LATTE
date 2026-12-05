import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    merged_df = pd.merge(df_portad, df_vlh, on='folio', how='inner')

    result_df = merged_df.groupby('ent')[['vlh18a', 'edad']].mean().reset_index()
    result_df['count'] = merged_df.groupby('ent')['folio'].count().values

    result_df = result_df[result_df['vlh18a'] > 0.05]
    result_df = result_df.sort_values(by='vlh18a', ascending=False)

    return result_df[['ent', 'vlh18a', 'edad', 'count']]