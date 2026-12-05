import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]

    # Map 'Borrowed helped HH events' (se05_1a) to boolean
    # 1: Borrowed
    mask_borrowed = df_se['se05_1a'] == 1.0

    # Compute average age for households where se05_1a == 1
    avg_age_borrowed = df_portad.loc[mask_borrowed, 'edad'].mean()

    # Filter for households where 'Last 12 months HHM produce/sell clothes' (inr02e) is Yes (1)
    # and 'Age Interviewed' (edad) > avg_age_borrowed
    mask_clothes_yes = df_inr['inr02e'] == 1.0
    mask_age_high = df_portad['edad'] > avg_age_borrowed

    # Join conditions on 'folio'
    merged = df_portad.merge(df_inr, on='folio', how='inner')

    # Apply filters
    result_df = merged[(mask_clothes_yes) & (mask_age_high)]

    # Select required columns and sort by original order (index)
    # The merge preserves the order of the left table (df_portad) if we use how='inner' and sort=False,
    # but to be safe and explicit about "original order of the data" referring to the input dataset order,
    # we should rely on the index of the original df_portad.
    # Since we merged, the index might be reset. Let's reset index of portad first to ensure order is preserved by folio if needed,
    # but the prompt says "original order of the data". Usually this means the order in the source table.
    # Assuming df_portad is the source of truth for order.
    
    # Re-merge ensuring we keep the index order of df_portad
    # We can set index on portad, merge, then reset.
    df_portad_indexed = df_portad.set_index('folio')
    df_inr_indexed = df_inr.set_index('folio')
    
    merged_indexed = df_portad_indexed.join(df_inr_indexed)
    
    # Apply masks
    final_df = merged_indexed.loc[(merged_indexed['inr02e'] == 1.0) & (merged_indexed['edad'] > avg_age_borrowed)]
    
    # Select columns
    final_df = final_df[['folio', 'edad', 'ent', 'inr02e']]
    
    # Rename columns as requested
    final_df = final_df.rename(columns={
        'folio': 'Household ID',
        'edad': 'Age Interviewed',
        'ent': 'State',
        'inr02e': 'Last 12 months HHM produce/sell clothes'
    })
    
    # Reset index to have a clean dataframe, though order is maintained by the join on folio which matches portad order
    # Actually, join on index preserves the order of the left dataframe (df_portad_indexed).
    # So the order is correct.
    
    return final_df.reset_index(drop=True)