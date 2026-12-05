import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    
    # Filter households where HHM owns motor car is "No" (3) and Value living house > 0
    mask_no_car = (df_ah['ah03d1'] == 3) & (df_ah['ah04d1_2'] > 0)
    households_no_car = df_ah[mask_no_car][['folio', 'ah03d1', 'ah04a_2']].copy()
    households_no_car.columns = ['folio', 'owns_motor_car', 'value_living_house']
    
    # Filter households where HHM owns motor car is "Yes" (1) and Value living house > 0
    mask_yes_car = (df_ah['ah03d1'] == 1) & (df_ah['ah04a_2'] > 0)
    households_yes_car = df_ah[mask_yes_car][['ah04a_2']].copy()
    
    # Calculate average value of living house for households with motor car
    avg_value_yes_car = households_yes_car['ah04a_2'].mean()
    
    # Filter households_no_car where value_living_house > avg_value_yes_car
    result = households_no_car[households_no_car['value_living_house'] > avg_value_yes_car]
    
    return result