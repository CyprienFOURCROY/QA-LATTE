import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df = df_in.merge(df_portad[['folio', 'ent', 'edad']], on='folio', how='inner')
    df_filtered = df[df['in02a10'] > 0]
    agg = (
        df_filtered
        .groupby('ent')
        .agg(average_age=('edad', 'mean'), count=('folio', 'count'))
        .reset_index()
    )
    agg = agg[agg['average_age'] > 35]
    agg = agg.sort_values('average_age', ascending=False).head(5)
    return agg[['ent', 'average_age', 'count']]