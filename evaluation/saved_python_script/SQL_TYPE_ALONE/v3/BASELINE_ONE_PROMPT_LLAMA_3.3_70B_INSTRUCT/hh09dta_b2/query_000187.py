import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_inr = tables["ii_inr"]
    df_nna = tables["ii_nna"]
    df_se = tables["ii_se"]

    # Filter households whose "Individual ID" is "01" and whose "State" is "Oaxaca"
    oaxaca_households = df_portad[(df_portad['ls'] == '01') & (df_portad['ent'] == 20)]

    # Compute average "Age Interviewed" over these households
    avg_age = oaxaca_households['edad'].mean()

    # Filter households whose "Individual ID" is "01" and whose "HHM owns/shares non-ag business" is "Yes"
    non_ag_households = df_nna[(df_nna['ls'] == '01') & (df_nna['nna01'] == 1)]

    # Merge non_ag_households with df_portad on 'folio'
    merged_df = pd.merge(non_ag_households, df_portad, on='folio')

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed"
    result_df = merged_df[merged_df['edad'] > avg_age]

    # Merge result_df with other dataframes on 'folio'
    result_df = pd.merge(result_df, df_in, on='folio')
    result_df = pd.merge(result_df, df_inr, on='folio')
    result_df = pd.merge(result_df, df_se, on='folio')

    return result_df