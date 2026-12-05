import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    merged_df = pd.merge(df_portad, df_ah, on='folio')

    no_living_house_df = merged_df[merged_df['ah03a'] == 3]

    state_avg_age = no_living_house_df.groupby('ent')['edad'].agg(['mean', 'count']).reset_index()

    state_avg_age = state_avg_age[state_avg_age['count'] >= 20]

    top_5_states = state_avg_age.nlargest(5, 'mean')

    result_df = top_5_states[['ent', 'mean', 'count']]

    result_df.columns = ['State', 'Average Age', 'Number of Households']

    return result_df