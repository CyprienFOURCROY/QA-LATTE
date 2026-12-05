import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_crh, on='folio')
    
    # Filter the merged dataframe where 'crh02_1' is 'Value'
    filtered_df = merged_df[merged_df['crh02_1'] == 1]
    
    # Group the filtered dataframe by 'folio' and count the number of rows for each group
    grouped_df = filtered_df.groupby('folio').size().reset_index(name='count')
    
    # Find the maximum count
    max_count = grouped_df['count'].max()
    
    return pd.DataFrame({"max_count": [max_count]})