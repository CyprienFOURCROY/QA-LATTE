import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households where "Last 12 months received Liconsa Milk?" is "Yes"
    # This corresponds to column 'in03a' in table 'ii_in'
    # Values: 1: Yes, 3: No, 8: DK
    mask_liconsa = df_in['in03a'] == 1.0
    df_filtered = df_in[mask_liconsa].copy()

    # If no households match, return empty dataframe
    if df_filtered.empty:
        return pd.DataFrame(columns=['folio', 'in03a'])

    # Merge with 'ii_ah' to get asset values
    # We need to join on 'folio'
    df_merged = df_filtered.merge(df_ah, on='folio', how='left')

    # Extract "Value electronic device"
    # Column name is 'ah04e_2'
    # Missing values count as 0
    df_merged['value_electronic_device'] = df_merged['ah04e_2'].fillna(0)

    # Calculate total value per household (folio)
    # Since we might have multiple individuals per household in the sample, 
    # but the question asks for "households", we should aggregate by folio.
    # However, the sample data shows unique folios per row in the provided snippets.
    # Let's assume one row per household in the filtered set or sum if duplicates exist.
    # Given the context of "households", summing the values for that folio is appropriate.
    household_totals = df_merged.groupby('folio')['value_electronic_device'].sum().reset_index()
    household_totals.columns = ['folio', 'total_value_electronic_device']

    # Sort by total value descending and take top 10
    top_10 = household_totals.nlargest(10, 'total_value_electronic_device')

    # Retrieve all recorded information for these households from the original 'ii_in' table
    # We need to map the top 10 folios back to the full record in 'ii_in'
    # Note: There might be multiple rows per folio in 'ii_in' if the dataset has multiple individuals per household.
    # The question asks for "Which 10 households... Give all their recorded information."
    # This implies returning the rows corresponding to these households.
    
    # Get the list of top 10 folios
    top_folios = top_10['folio'].tolist()

    # Filter the original 'ii_in' dataframe to include only these folios
    # We also need to ensure we only include rows where in03a == 1 (Liconsa Milk Yes)
    # because the condition applies to the household.
    result_df = df_in[df_in['folio'].isin(top_folios) & (df_in['in03a'] == 1.0)].copy()

    # Sort by folio for consistency
    result_df = result_df.sort_values(by=['folio'])

    return result_df