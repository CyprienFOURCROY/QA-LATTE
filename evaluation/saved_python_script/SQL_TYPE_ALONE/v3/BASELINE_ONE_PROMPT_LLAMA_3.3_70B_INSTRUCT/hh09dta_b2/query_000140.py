import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]
    df_portad = tables["ii_portad"]

    df_vlh = df_vlh[df_vlh['vlh04'] == 1]
    df_nna = df_nna[df_nna['nna01'] == 1]

    df_portad = df_portad[df_portad['rel'] == 20.0]

    df_vlh = df_vlh[['folio']]
    df_nna = df_nna[['folio']]
    df_portad = df_portad[['folio']]

    df_vlh_nna = pd.merge(df_vlh, df_nna, on='folio', how='inner')
    df_vlh_nna_portad = pd.merge(df_vlh_nna, df_portad, on='folio', how='inner')

    average_count = df_vlh_nna_portad.shape[0] / df_vlh_nna.shape[0]

    return pd.DataFrame({"average_count": [average_count]})