import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Merge the tables on 'folio'
    merged_df = df_portad.merge(df_ah, on='folio', how='inner')
    
    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes"
    # This corresponds to column 'inr02a' in the 'ii_inr' table, but that table is not in the provided schema.
    # Re-reading the prompt: The question asks about "Last 12 months HHM produce/sell dairy food".
    # Looking at the schema provided:
    # - ii_portad: edad, ent, folio, ls, rel
    # - ii_ah: ah03a...ah06n_2, folio, ls
    # - ii_vlh: folio, vlh01a...vlh18a
    # - ii_inr: folio, inr02a...inr05k_1, ls
    #
    # The table 'ii_inr' IS present in the schema description.
    # Let's re-extract the tables correctly.
    
    df_inr = tables["ii_inr"]
    
    # Merge all necessary tables
    merged_df = df_portad.merge(df_ah, on='folio', how='inner')
    merged_df = merged_df.merge(df_inr, on='folio', how='inner')
    
    # Filter for households where 'inr02a' (Last 12 months HHM produce/sell dairy food) is 1 (Yes)
    # Note: The schema says 'inr02a' is float32, and possible values are 1 (Yes) and 3 (No).
    filtered_df = merged_df[merged_df['inr02a'] == 1.0]
    
    # Calculate total "Value electronic device"
    # This corresponds to column 'ah04e_2' in the 'ii_ah' table.
    # Missing values count as 0.
    # We sum the values for each household (folio).
    value_electronic_device = filtered_df['ah04e_2'].fillna(0)
    
    # Group by household (folio) and sum the values
    household_totals = value_electronic_device.groupby(filtered_df['folio']).sum()
    
    # Calculate the average of these household totals
    average_total = household_totals.mean()
    
    return pd.DataFrame({"average_value": [average_total]})