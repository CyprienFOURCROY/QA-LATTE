import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households where HHM owns/shares non-ag business (nna01 == 1)
    owns_business = df_nna[df_nna['nna01'] == 1.0]

    # Merge with ah table to get electronic device values
    merged = pd.merge(owns_business, df_ah, on='folio', how='inner')

    # Calculate average value of electronic device (ah04e_2) for these households
    avg_value = merged['ah04e_2'].mean()

    # Filter households where electronic device value > average
    result = merged[merged['ah04e_2'] > avg_value][['folio', 'ah04e_2']]

    return result