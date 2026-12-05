import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Filter households where Age Interviewed (edad) > 50
    # Note: The question asks for "all households", implying we aggregate at the household level.
    # We filter the portad table (which has individual records) to find unique households meeting the criteria.
    # Since the condition is on 'edad' (individual age), we assume a household qualifies if ANY member is > 50.
    # However, looking at the sample data, 'edad' seems to be the age of the interviewed individual.
    # The most logical interpretation for "households whose Age Interviewed is greater than 50" is to filter rows where edad > 50.
    # Then we aggregate the target variable at the household level (folio).
    
    # Filter individuals with age > 50
    filtered_portad = df_portad[df_portad['edad'] > 50]
    
    # Get the unique folios from these filtered individuals
    qualifying_folios = filtered_portad['folio'].unique()
    
    # Filter the income table (ii_in) to only include these qualifying households
    # If a household has multiple records in ii_in (unlikely given the schema usually implies one per HH), we sum them.
    # The column is 'in01a10_2' for "Amount received directly Other Government Program".
    df_in_filtered = df_in[df_in['folio'].isin(qualifying_folios)]
    
    # Sum the amounts for the specific column, treating NaN as 0
    total_amount = df_in_filtered['in01a10_2'].sum()
    
    return pd.DataFrame({"total_amount": [total_amount]})