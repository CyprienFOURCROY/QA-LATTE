import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Step 1: Identify households where "Amount received directly Other Government Program" (in02a10) > 0
    high_income_folios = df_in[df_in['in02a10'] > 0]['folio'].unique()

    # Step 2: Calculate the average "Age Interviewed" (edad) for these specific households
    # We filter df_portad based on the identified folios to calculate the average age.
    df_portad_subset = df_portad[df_portad['folio'].isin(high_income_folios)]
    
    if df_portad_subset.empty:
        # Handle case where no households match the income criteria
        avg_age = 0.0
    else:
        avg_age = df_portad_subset['edad'].mean()

    # Step 3: Filter households based on the criteria:
    # 1. "State" (ent) is "Oaxaca" (Code 20)
    # 2. "Age Interviewed" (edad) is greater than the calculated average
    
    oaxaca_households = df_portad[df_portad['ent'] == 20]
    
    result = oaxaca_households[oaxaca_households['edad'] > avg_age]
    
    # Step 4: Select required columns
    return result[['folio', 'edad', 'ent']]