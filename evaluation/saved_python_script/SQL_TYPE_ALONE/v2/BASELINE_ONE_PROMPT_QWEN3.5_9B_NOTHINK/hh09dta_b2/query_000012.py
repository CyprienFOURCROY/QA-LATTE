import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_ah = tables["ii_ah"]

    # Filter households where "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # and "State" is "Oaxaca" (ent == 20)
    # We need to join on 'folio'
    df_nna_oaxaca = df_nna[df_nna['nna01'] == 1].merge(
        df_portad[df_portad['ent'] == 20][['folio', 'ent']], on='folio', how='inner'
    )

    # Compute the average "Value wash machine/stove" (ah04f_2) over these households
    # ignoring missing values
    avg_wash_value = df_nna_oaxaca['ah04f_2'].dropna().mean()

    # Now filter households where:
    # 1. "HHM owns wash machine/stove?" is "Yes" (ah03f == 1)
    # 2. "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # 3. "State" is "Oaxaca" (ent == 20)
    # 4. "Value wash machine/stove" (ah04f_2) > avg_wash_value
    # We need to join all three tables on 'folio'
    df_filtered = df_ah[df_ah['ah03f'] == 1].merge(
        df_nna[df_nna['nna01'] == 1][['folio', 'nna01']], on='folio', how='inner'
    ).merge(
        df_portad[df_portad['ent'] == 20][['folio', 'ent']], on='folio', how='inner'
    )

    # Filter by average value
    df_filtered = df_filtered[df_filtered['ah04f_2'] > avg_wash_value]

    # Select the top 50 households with the highest "Value wash machine/stove"
    # Sort by ah04f_2 descending and take the first 50
    result = df_filtered.sort_values(by='ah04f_2', ascending=False).head(50)

    # Return Household ID ('folio') and Value wash machine/stove ('ah04f_2')
    return result[['folio', 'ah04f_2']]