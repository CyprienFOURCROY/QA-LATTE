import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]

    # Filter households whose "State" is "Oaxaca"
    df_portad_oaxaca = df_portad[df_portad['ent'] == 20.0]

    # Filter households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    df_se_lost_viv = df_se[df_se['se01d'] == 1.0]

    # Merge the two dataframes on 'folio'
    df_merged = pd.merge(df_portad_oaxaca, df_se_lost_viv, on='folio')

    # Compute the average "Age Interviewed" over all these households
    avg_age = df_merged['edad'].mean()

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed"
    df_filtered = df_merged[df_merged['edad'] > avg_age]

    # Merge with df_nna on 'folio'
    df_result = pd.merge(df_filtered, df_nna, on='folio')

    # Select the required columns
    df_result = df_result[['folio', 'edad', 'se01d', 'nna01']]

    return df_result