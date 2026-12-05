import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    merged_df = pd.merge(df_portad, df_crh, on='folio', how='inner')

    filtered_df = merged_df[merged_df['crh02_1'] == 1]

    state_avg_age = filtered_df.groupby('ent')['edad'].agg(['mean', 'count']).reset_index()

    state_avg_age = state_avg_age[state_avg_age['count'] >= 10]

    top_5_states = state_avg_age.nlargest(5, 'mean')

    return top_5_states[['ent', 'mean', 'count']].rename(columns={'ent': 'State', 'mean': 'Average Age', 'count': 'Number of Households'})