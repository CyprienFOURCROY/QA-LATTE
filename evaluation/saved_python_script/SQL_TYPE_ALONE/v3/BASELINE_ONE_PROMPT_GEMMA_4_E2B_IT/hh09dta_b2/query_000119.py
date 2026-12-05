import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # 1. Filter ii_in for households where "Last 12 months amount received TU CASA Y VIVIENDA RURAL" is 'Participates in the program and have received income' (code 1)
    condition = df_in['in01a3_1'] == 1.0
    df_in_filtered = df_in[condition]

    # 2. Merge the filtered data with ii_portad to get the State ('ent') for each household
    merged_df = pd.merge(
        df_in_filtered[['folio']],
        df_portad[['folio', 'ent']],
        on='folio',
        how='inner'
    )

    # 3. Group by State ('ent') and count the number of households
    result = merged_df.groupby('ent').size().reset_index(name='count')

    return result