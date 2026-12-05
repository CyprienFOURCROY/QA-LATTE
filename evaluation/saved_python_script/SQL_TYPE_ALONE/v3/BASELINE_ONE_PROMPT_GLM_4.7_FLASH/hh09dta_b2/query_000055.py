import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Filter households where 'Last 12 months received Liconsa Milk?' is Yes (value 1)
    df_in = tables['ii_in']
    liconsa_yes_folios = df_in[df_in['in03a'] == 1]['folio'].unique()

    # Calculate total 'Value electronic device' per household
    df_ah = tables['ii_ah']
    # Fill missing values with 0 as per instructions
    df_ah['ah04e_2'] = df_ah['ah04e_2'].fillna(0)
    
    # Group by household and sum the value of electronic devices
    household_totals = df_ah.groupby('folio')['ah04e_2'].sum().reset_index(name='total_electronic_value')

    # Get the top 10 households by this total
    top_10_households = household_totals.nlargest(10, 'total_electronic_value')

    # Get the list of folios for the top 10 households
    selected_folios = top_10_households['folio'].tolist()

    # Retrieve all recorded information for these households from all tables
    df_portad = tables['ii_portad'][tables['ii_portad']['folio'].isin(selected_folios)]
    df_inr = tables['ii_inr'][tables['ii_inr']['folio'].isin(selected_folios)]
    df_ah = tables['ii_ah'][tables['ii_ah']['folio'].isin(selected_folios)]
    df_in = tables['ii_in'][tables['ii_in']['folio'].isin(selected_folios)]

    # Concatenate all selected dataframes
    result = pd.concat([df_portad, df_inr, df_ah, df_in], ignore_index=True)

    return result