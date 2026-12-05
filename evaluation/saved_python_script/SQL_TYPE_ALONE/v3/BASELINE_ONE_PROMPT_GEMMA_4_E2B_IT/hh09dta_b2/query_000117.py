import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]

    # Step 1: Filter households where "Last 12 months money owed credit/loans" (crh02_1) is "Value"
    filtered_crh = df_crh[df_crh['crh02_1'] == 'Value'].copy()

    # Step 2: Calculate the average "Last 12 months money value in pesos owed credit/loans" (crh02_2)
    # Ignoring missing values (NaNs)
    avg_crh02_2 = filtered_crh['crh02_2'].mean()

    # Step 3: Filter these households whose "Last 12 months money value in pesos owed credit/loans" is greater than the average
    filtered_crh_above_avg = filtered_crh[filtered_crh['crh02_2'] > avg_crh02_2]

    # Step 4: Sort and select the top 10 based on "Last 12 months money value in pesos owed credit/loans"
    top_10 = filtered_crh_above_avg.sort_values(by='crh02_2', ascending=False).head(10)

    # Step 5: Join with ii_portad to get the State ('ent')
    result = pd.merge(top_10, df_portad[['folio', 'ent']], on='folio', how='left')

    # Step 6: Select required columns
    final_result = result[['folio', 'ent', 'crh02_2']]

    return final_result