import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]
    
    # Merge household member and village-level data on folio
    df = df_ah.merge(df_vlh[['folio', 'vlh04']], on='folio', how='inner')
    
    # Apply the required filters
    df = df[(df['ah03d'] == 1) & (df['ah04e_1'] == 1) & (df['vlh04'].isin([3, 4]))]
    
    # Merge with household-level data to get state
    df = df.merge(df_portad[['folio', 'ent']], on='folio', how='inner')
    
    # Treat missing values in electronic device value as 0
    df['ah04e_2'] = df['ah04e_2'].fillna(0)
    
    # Aggregate by state
    result = (
        df.groupby('ent')
          .agg(
              Total_Value_Electronic_Device=('ah04e_2', 'sum'),
              Household_Count=('folio', 'nunique')
          )
          .reset_index()
          .sort_values('Total_Value_Electronic_Device', ascending=False)
          .head(5)
          .rename(columns={'ent': 'State'})
    )
    
    return result