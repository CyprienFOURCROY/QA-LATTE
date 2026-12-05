import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_vlh = tables["ii_vlh"]

    # Merge tables on 'folio'
    df_merged = pd.merge(df_portad, df_se, on='folio')
    df_merged = pd.merge(df_merged, df_vlh, on='folio')

    # Filter 'Last 5 years HH: lost viv/neg natural disaster' is 'Yes'
    df_filtered = df_merged[df_merged['se01d'] == 1]

    # Filter 'Entered force rob in HH: Yes, into the dwelling you currently live in' is 'Yes, into the dwelling you currently live in'
    df_filtered = df_filtered[df_filtered['vlh12a_a'] == 1]

    # Filter 'State' is 'Oaxaca'
    df_filtered = df_filtered[df_filtered['ent'] == 20]

    # Calculate average 'Age Interviewed' over all households
    avg_age = df_portad['edad'].mean()

    # Filter 'Age Interviewed' is greater than the average 'Age Interviewed'
    df_filtered = df_filtered[df_filtered['edad'] > avg_age]

    # Calculate average 'Age Interviewed'
    avg_age_filtered = df_filtered['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age_filtered]})