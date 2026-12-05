import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Merge with se table to get households that lost home due to natural disaster
    merged_se = pd.merge(oaxaca_households, df_se, on='folio', how='inner')
    lost_home = merged_se[merged_se['se01d'] == 1.0]

    # Calculate average age of these households
    avg_age = lost_home['edad'].mean()

    # Filter households where age > average age
    result = lost_home[lost_home['edad'] > avg_age]

    # Merge with nna table to get non-ag business ownership
    final_result = pd.merge(result, df_nna, on='folio', how='inner')

    # Select required columns
    output = final_result[['folio', 'edad', 'se01d', 'nna01']]

    # Rename columns for clarity
    output.columns = ['Household ID', 'Age Interviewed', 'Last 5 years HH: lost viv/neg natural disaster', 'HHM owns/shares non-ag business']

    return output