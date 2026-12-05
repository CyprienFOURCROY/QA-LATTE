import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # 1. Join ii_portad and ii_crh on 'folio'
    df_merged = pd.merge(df_portad, df_crh, on='folio', how='inner')

    # 2. Filter households where "Last 12 months money owed credit/loans" (crh02_1) is "Value" (1)
    df_filtered = df_merged[df_merged['crh02_1'] == 1].copy()

    # 3. Calculate the average "Last 12 months money value in pesos owed credit/loans" (crh02_2), ignoring missing values
    # We only consider rows where crh02_2 is not NaN
    avg_loans_by_state = df_filtered.groupby('ent')['crh02_2'].agg(
        average_loans='mean',
        count='size'
    ).reset_index()

    # 4. Filter states where the average is at least 2000
    df_filtered_avg = avg_loans_by_state[avg_loans_by_state['average_loans'] >= 2000]

    # 5. Sort and select the top 5
    df_result = df_filtered_avg.sort_values(by='average_loans', ascending=False).head(5)

    # Rename columns for clarity if needed, but the requirement asks for the average and the number of households.
    return df_result