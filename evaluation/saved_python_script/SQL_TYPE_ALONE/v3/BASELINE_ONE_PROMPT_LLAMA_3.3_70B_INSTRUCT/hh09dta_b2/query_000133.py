import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]

    df_portad = df_portad[df_portad['ls'] == '01']
    df_se = df_se[df_se['se01d'] == 1.0]
    df_nna = df_nna[df_nna['nna01'] == 1.0]

    df_portad = pd.merge(df_portad, df_se, on='folio')
    df_portad = pd.merge(df_portad, df_nna, on='folio')

    df_portad = df_portad.groupby('ent').agg({'edad': 'mean', 'folio': 'count'}).reset_index()
    df_portad = df_portad.rename(columns={'folio': 'count', 'ent': 'State', 'edad': 'average_age'})

    df_portad = df_portad.sort_values(by='count', ascending=False).head(5)

    return df_portad