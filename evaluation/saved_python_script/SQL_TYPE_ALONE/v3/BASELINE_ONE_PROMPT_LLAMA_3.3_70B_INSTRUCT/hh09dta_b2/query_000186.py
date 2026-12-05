import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    merged_df = pd.merge(df_portad, df_crh, on='folio')
    
    filtered_df = merged_df[(merged_df['crh02_1'] == 1) & (merged_df['edad'] >= 18)]
    
    state_avg_age = filtered_df.groupby('ent')['edad'].agg(['mean', 'count']).reset_index()
    state_avg_age = state_avg_age[state_avg_age['mean'] > 35]
    
    top_5_states = state_avg_age.nlargest(5, 'mean')[['ent', 'mean', 'count']]
    top_5_states.columns = ['State', 'Average Age', 'Number of Households']
    
    return top_5_states