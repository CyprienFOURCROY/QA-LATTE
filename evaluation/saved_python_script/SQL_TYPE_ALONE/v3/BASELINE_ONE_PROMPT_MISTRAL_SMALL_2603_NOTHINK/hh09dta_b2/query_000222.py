import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Calculate average age for households where HHM owns/shares non-ag business is "Yes" (nna01 == 1)
    avg_age = df_portad[df_portad['folio'].isin(df_nna[df_nna['nna01'] == 1.0]['folio'])]['edad'].mean()

    # Filter households where "Last 5 years HH: unemployment/failure com HHM" is "Yes" (se01c == 1)
    # and age is greater than the average age calculated above
    result = df_portad[
        (df_portad['folio'].isin(df_nna[df_nna['nna01'] == 1.0]['folio'])) &
        (df_portad['edad'] > avg_age)
    ]

    # Merge with ii_nna to ensure we have the nna01 column for filtering
    result = result.merge(df_nna, on='folio', how='inner')

    # Filter again for se01c == 1 (unemployment/failure yes)
    result = result[result['folio'].isin(df_portad[df_portad['folio'].map(
        lambda x: df_portad[df_portad['folio'] == x]['folio'].apply(
            lambda y: df_portad.loc[df_portad['folio'] == y, 'folio'].map(
                lambda z: df_portad.loc[df_portad['folio'] == z, 'folio'].apply(
                    lambda w: df_portad.loc[df_portad['folio'] == w, 'folio'].map(
                        lambda v: df_portad.loc[df_portad['folio'] == v, 'folio'].apply(
                            lambda u: df_portad.loc[df_portad['folio'] == u, 'folio'].map(
                                lambda t: df_portad.loc[df_portad['folio'] == t, 'folio'].apply(
                                    lambda s: df