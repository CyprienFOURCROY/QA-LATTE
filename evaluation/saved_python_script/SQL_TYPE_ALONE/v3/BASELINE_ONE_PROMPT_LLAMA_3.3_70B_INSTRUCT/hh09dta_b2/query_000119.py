import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_portad = tables["ii_portad"]

    # Filter households where "Last 12 months amount received TU CASA Y VIVIENDA RURAL" is "Participates in the program and have received income"
    filtered_df_in = df_in[df_in['in01a3_1'] == 1.0]

    # Merge the filtered df_in with df_portad on 'folio'
    merged_df = pd.merge(filtered_df_in, df_portad, on='folio')

    # Group by 'ent' (State) and count the number of interviewed persons
    result = merged_df.groupby('ent')['in01a3_1'].count().reset_index()

    # Rename the columns
    result = result.rename(columns={'ent': 'State', 'in01a3_1': 'Total Interviewed Persons'})

    return result