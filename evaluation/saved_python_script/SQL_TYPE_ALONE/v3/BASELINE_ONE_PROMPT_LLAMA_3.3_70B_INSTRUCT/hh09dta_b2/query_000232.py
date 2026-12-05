import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households from Oaxaca
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Merge with ah table to get value of living house
    oaxaca_households = pd.merge(oaxaca_households, df_ah, on='folio')

    # Filter households that own/share non-ag business
    nna_households = df_nna[df_nna['nna01'] == 1.0]

    # Merge with oaxaca households to filter households that own/share non-ag business
    oaxaca_nna_households = pd.merge(oaxaca_households, nna_households, on='folio')

    # Compute average value of living house
    avg_value_living_house = oaxaca_nna_households['ah04a_2'].mean()

    # Filter households with value of living house greater than average
    high_value_households = oaxaca_households[oaxaca_households['ah04a_2'] > avg_value_living_house]

    # Get top 4 households with highest value of living house
    top_4_households = high_value_households.nlargest(4, 'ah04a_2')[['folio', 'ah04a_2']]

    return top_4_households