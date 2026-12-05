import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]

    # Filter households whose "State" is "Oaxaca", whose "HHM owns/shares non-ag business" is "Yes" and whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = df_portad[(df_portad['ent'] == 20) & (df_nna['nna01'] == 1) & (df_crh['crh02_1'] == 1)]

    # Compute the average "Age Interviewed" over all households whose "State" is "Oaxaca", before keeping only those whose "HHM owns/shares non-ag business" is "Yes" and whose "Last 12 months money owed credit/loans" is "Value"
    avg_age = filtered_df['edad'].mean()

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed"
    filtered_df = filtered_df[filtered_df['edad'] > avg_age]

    # Sort the filtered households by "Age Interviewed" in descending order and select the top 5
    top_5_hh = filtered_df.nlargest(5, 'edad')

    # Return the "Age Interviewed" of the top 5 households
    return pd.DataFrame({'Age Interviewed': top_5_hh['edad']})