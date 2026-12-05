import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]

    # 1. Filter ii_se for households where "Last 5 years HH: lost viv/neg natural disaster" is "Yes" (se01d == 1)
    df_lost_disaster = df_se[df_se['se01d'] == 1]

    # 2. Join the filtered data with ii_crh on 'folio'
    df_merged = pd.merge(df_lost_disaster[['folio']], df_crh[['folio', 'crh04_2']], on='folio', how='inner')

    # 3. Join with ii_portad to get the 'ent' (State)
    df_final = pd.merge(df_merged, df_portad[['folio', 'ent']], on='folio', how='inner')

    # 4. Calculate the average of 'crh04_2' grouped by 'ent'
    # We ignore missing values (NaNs) by default in the mean calculation
    average_debts = df_final.groupby('ent')['crh04_2'].mean()

    # 5. Identify the top 10 states with the highest average debt value
    top_10_states = average_debts.sort_values(ascending=False).head(10)

    # 6. Format the output
    result_df = top_10_states.reset_index()
    result_df.columns = ['State_Code', 'Average_Total_Debts_Interests']

    return result_df