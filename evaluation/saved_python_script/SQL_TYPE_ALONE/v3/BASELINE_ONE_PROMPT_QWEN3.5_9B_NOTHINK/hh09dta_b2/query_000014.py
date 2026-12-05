import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Merge the tables on 'folio'
    merged_df = pd.merge(df_portad, df_vlh, on='folio', how='inner')
    
    # Filter households where "Number of times robbed in HH" (vlh13) is greater than 0
    # Note: vlh13 is a float32 column, so we check > 0.0
    filtered_df = merged_df[merged_df['vlh13'] > 0.0]
    
    # Group by 'ent' (State) and calculate the mean of 'edad' (Age Interviewed)
    result = filtered_df.groupby('ent')['edad'].mean().reset_index()
    result.columns = ['ent', 'average_age']
    
    # Sort by average_age in descending order and take the top 5
    top_5 = result.nlargest(5, 'average_age')
    
    # Reorder columns to match the expected output format if necessary, 
    # but the example shows {"average_age": [avg_age]} for scalar.
    # For multiple rows, we return the dataframe with the calculated values.
    # The question asks for "Which 5 values of State... and that average".
    # So we return a dataframe with 'ent' and 'average_age'.
    
    return top_5