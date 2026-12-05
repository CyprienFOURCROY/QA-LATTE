import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # 1. Filter ii_ah for households where "HHM owns electronic device?" (ah03e) is "Yes" (1)
    df_ah_filtered = df_ah[df_ah['ah03e'] == 1].copy()

    # 2. Merge ii_portad and filtered ii_ah on 'folio'
    df_merged = pd.merge(
        df_portad[['folio', 'ent']],
        df_ah_filtered[['folio', 'ah04e_2']],
        on='folio',
        how='inner'
    )

    # 3. Handle missing values in 'Value electronic device' (ah04e_2) by setting them to 0
    df_merged['Value_electronic_device'] = df_merged['ah04e_2'].fillna(0)

    # 4. Calculate the average 'Value electronic device' per 'State' (ent)
    avg_values = df_merged.groupby('ent')['Value_electronic_device'].mean()

    # 5. Identify the top 10 states with the highest average
    top_10_states = avg_values.sort_values(ascending=False).head(10)

    # Format the result as a DataFrame
    result_df = top_10_states.reset_index()
    result_df.columns = ['State', 'Average Value Electronic Device']

    return result_df