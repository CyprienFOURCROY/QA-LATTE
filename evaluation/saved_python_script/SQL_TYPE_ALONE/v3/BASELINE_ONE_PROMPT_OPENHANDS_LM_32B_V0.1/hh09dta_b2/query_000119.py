import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households that participated in the program and received income from TU CASA Y VIVIENDA RURAL
    filtered_households = df_in[df_in['in01a3_1'] == 1]['folio'].unique()

    # Get the count of interviewed persons per state for these households
    result = (
        df_portad[df_portad['folio'].isin(filtered_households)]
        .groupby('ent')
        .size()
        .reset_index(name='count')
    )

    return result