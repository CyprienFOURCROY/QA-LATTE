import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # 1. Filter households where "Last 12 months money owed credit/loans" (crh02_1) is "Value" (1)
    df_crh_filtered = df_crh[df_crh['crh02_1'] == 1].copy()

    # 2. Merge filtered data with portad data to get 'ent' (State) and 'edad' (Age Interviewed)
    df_merged = pd.merge(df_crh_filtered[['folio', 'crh02_2']], df_portad[['folio', 'ent', 'edad']], on='folio', how='inner')

    # 3. Group by State ('ent') and calculate required averages
    # We calculate the average of 'crh02_2' (money value) and 'edad' (age), ignoring missing values.
    agg_results = df_merged.groupby('ent').agg(
        avg_money_value=('crh02_2', 'mean'),
        avg_age=('edad', 'mean')
    ).reset_index()

    # 4. Sort by average money value in descending order and select the top 5
    top_5_states = agg_results.sort_values(by='avg_money_value', ascending=False).head(5)

    return top_5_states