import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "Last 12 months amount received TU CASA Y VIVIENDA RURAL" is "Participates in the program and have received income"
    filtered_df = df_in[df_in["in01a3_1"] == 1]

    # Merge the filtered households with the portad table to get the state
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group by state and count the number of interviewed persons whose "Last 12 months amount received TU CASA Y VIVIENDA RURAL" is "Participates in the program and have received income"
    result_df = merged_df.groupby("ent")["in01a3_1"].count().reset_index()

    # Rename the count column to "total"
    result_df = result_df.rename(columns={"in01a3_1": "total"})

    return result_df