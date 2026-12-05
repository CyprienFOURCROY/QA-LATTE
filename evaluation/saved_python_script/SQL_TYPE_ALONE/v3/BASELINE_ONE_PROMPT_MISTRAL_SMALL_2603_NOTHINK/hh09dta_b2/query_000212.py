import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_in = tables["ii_in"]

    # Filter households where HHM owns/shares non-ag business is "Yes" (nna01 == 1)
    nna_yes = df_nna[df_nna['nna01'] == 1.0]

    # Calculate average "Amount received directly PROCAMPO" for these households
    avg_procampo = df_in[df_in['folio'].isin(nna_yes['folio'])]['in02a2'].mean()

    # Filter households where "Amount received directly PROCAMPO" > 0 and > average
    filtered = df_in[(df_in['in02a2'] > 0) & (df_in['in02a2'] > avg_procampo)][['folio', 'in02a2']]

    return filtered