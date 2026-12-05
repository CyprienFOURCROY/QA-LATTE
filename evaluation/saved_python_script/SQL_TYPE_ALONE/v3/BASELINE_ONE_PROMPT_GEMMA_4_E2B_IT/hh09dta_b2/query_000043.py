import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Step 1: Filter ii_portad for State = Oaxaca (ent = 20)
    df_portad_filtered = df_portad[df_portad['ent'] == 20].copy()

    # Step 2: Filter ii_in for "Amount received directly Other Government Program" > 0 (in02a10 > 0)
    df_in_filtered = df_in[df_in['in02a10'] > 0].copy()

    # Step 3: Filter ii_crh for "Which type of institution HHM have savings: Bank" (crh01_1b = 2)
    df_crh_filtered = df_crh[df_crh['crh01_1b'] == 2].copy()

    # Step 4: Filter ii_crh for "Last 12 months money owed credit/loans" = "Value" (crh02_1 = 1)
    df_crh_filtered = df_crh_filtered[df_crh_filtered['crh02_1'] == 1].copy()

    # Step 5: Join the filtered dataframes on 'folio'
    merged_df = pd.merge(df_portad_filtered, df_in_filtered, on='folio', how='inner')
    merged_df = pd.merge(merged_df, df_crh_filtered, on='folio', how='inner')

    # Step 6: Calculate the average "Age Interviewed" (edad)
    if not merged_df.empty:
        average_age = merged_df['edad'].mean()
    else:
        average_age = np.nan

    return pd.DataFrame({"average_age": [average_age]})