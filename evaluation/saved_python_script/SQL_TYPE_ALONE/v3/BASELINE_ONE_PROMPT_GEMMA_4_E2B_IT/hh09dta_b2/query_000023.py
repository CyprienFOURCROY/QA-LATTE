import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]

    # 1. Calculate the average "Age Interviewed" for households whose "State" is "Oaxaca" (ent=20)
    df_oaxaca = df_portad[df_portad['ent'] == 20]
    avg_age_oaxaca = df_oaxaca['edad'].mean()

    # 2. Filter households based on the criteria:
    # a) State is Oaxaca (ent=20)
    # b) HHM owns/shares non-ag business is Yes (nna01=1)
    # c) Last 12 months money owed credit/loans is Value (crh02_1=1)

    # Filter ii_portad for Oaxaca
    df_p_oaxaca = df_portad[df_portad['ent'] == 20]

    # Filter ii_nna for Yes (1)
    df_nna_yes = df_nna[df_nna['nna01'] == 1.0]

    # Filter ii_crh for Value (1)
    df_crh_value = df_crh[df_crh['crh02_1'] == 1.0]

    # Merge the filtered dataframes
    merged_df = pd.merge(df_p_oaxaca, df_nna_yes, on='folio', how='inner')
    merged_df = pd.merge(merged_df, df_crh_value, on='folio', how='inner')

    # 3. Filter the merged group where "Age Interviewed" is greater than the calculated average
    filtered_df = merged_df[merged_df['edad'] > avg_age_oaxaca]

    # 4. Select the 5 households with the highest "Age Interviewed"
    result_df = filtered_df.sort_values(by='edad', ascending=False).head(5)

    # Return the result
    return result_df[['edad']].reset_index(drop=True)