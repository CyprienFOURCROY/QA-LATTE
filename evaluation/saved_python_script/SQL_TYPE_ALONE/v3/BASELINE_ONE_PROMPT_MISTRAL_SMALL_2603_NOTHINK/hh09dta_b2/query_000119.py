import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households where "Last 12 months amount received TU CASA Y VIVIENDA RURAL" is "Participates in the program and have received income"
    # This corresponds to in01a3_1 == 1
    participating_households = df_in[df_in['in01a3_1'] == 1.0]['folio'].unique()

    # Filter portad for these households
    filtered_portad = df_portad[df_portad['folio'].isin(participating_households)]

    # Group by state and count interviewed persons per state
    result = filtered_portad.groupby('ent').size().reset_index(name='count')

    return result