import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]

    # Filter households where HHM owns/shares non-ag business is "Yes"
    nna_yes = df_nna[df_nna['nna01'] == 1.0]

    # Merge with crh table to get money paid information
    merged = pd.merge(nna_yes, df_crh, on='folio', how='inner')

    # Filter households where "How much money has the household paid in the last 12 months" is "Value" (1.0)
    paid_value = merged[merged['crh03_1'] == 1.0]

    # Calculate average "Value money paid in pesos last 12 months" for these households
    avg_paid = paid_value['crh03_2'].mean()

    # Filter households where "HHM owns/shares non-ag business" is "Yes" and paid > average
    result = nna_yes.merge(df_crh, on='folio', how='inner')
    result = result[(result['nna01'] == 1.0) & (result['crh03_1'] == 1.0) & (result['crh03_2'] > avg_paid)]

    # Select required columns
    output = result[['folio', 'crh03_2']]

    return output