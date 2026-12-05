import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households in Oaxaca (ent = 20) where HHM owns/shares non-ag business (nna01 = 1)
    oaxaca_business = df_portad.merge(df_nna, on='folio')
    oaxaca_business = oaxaca_business[(oaxaca_business['ent'] == 20.0) & (oaxaca_business['nna01'] == 1.0)]

    # Group by state (ent) and calculate average age
    result = oaxaca_business.groupby('ent')['edad'].mean().reset_index()

    # Sort by average age descending
    result = result.sort_values('edad', ascending=False)

    return result