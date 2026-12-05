import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]

    # 1. Filter ii_portad for State "Oaxaca" (ent = 20)
    df_portad_filtered = df_portad[df_portad['ent'] == 20]

    # 2. Filter ii_se for "Last 5 years HH: lost viv/neg natural disaster" = "Yes" (se01d = 1)
    df_se_filtered = df_se[df_se['se01d'] == 1]

    # 3. Filter ii_crh for "Last 12 months money owed credit/loans" = "Value" (crh02_1 = 1)
    df_crh_filtered = df_crh[df_crh['crh02_1'] == 1]

    # 4. Join the filtered dataframes on 'folio'
    merged_df = df_portad_filtered.merge(df_se_filtered, on='folio', how='inner')
    final_df = merged_df.merge(df_crh_filtered, on='folio', how='inner')

    # 5. Calculate metrics
    
    # Total number of households
    total_households = len(final_df)
    
    # Average "Last 12 months money value in pesos owed credit/loans" (crh02_2), ignoring missing values
    average_crh02_2 = final_df['crh02_2'].mean()

    return pd.DataFrame({
        "total_households": [total_households],
        "average_crh02_2": [average_crh02_2]
    })