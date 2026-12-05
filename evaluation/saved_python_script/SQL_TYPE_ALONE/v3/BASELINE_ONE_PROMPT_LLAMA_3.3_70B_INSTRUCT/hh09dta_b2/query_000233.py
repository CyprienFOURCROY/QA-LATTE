import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]

    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_su, on='folio')

    # Filter the data
    filtered_df = merged_df[(merged_df['ent'] == 20.0) & (merged_df['in02a10'] > 0) & (merged_df['su237'] > 0)]

    # Get the 5 households with the highest 'Age Interviewed'
    result_df = filtered_df.nlargest(5, 'edad')[['folio', 'edad']]

    return result_df