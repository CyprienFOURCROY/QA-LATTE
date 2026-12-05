import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_nna = tables["ii_nna"]

    # Filter households from Oaxaca where HHM does not own/share non-ag business
    oaxaca_no_non_ag = df_portad.merge(df_nna, on='folio')
    oaxaca_no_non_ag = oaxaca_no_non_ag[(oaxaca_no_non_ag['ent'] == 20) & (oaxaca_no_non_ag['nna01'] == 2)]

    # Calculate average age of these households
    avg_age_oaxaca_no_non_ag = oaxaca_no_non_ag['edad'].mean()

    # Filter households from Oaxaca where HHM owns/shares non-ag business and age is greater than average
    oaxaca_yes_non_ag = df_portad.merge(df_nna, on='folio')
    result = oaxaca_yes_non_ag[(oaxaca_yes_non_ag['ent'] == 20) & (oaxaca_yes_non_ag['nna01'] == 1) & (oaxaca_yes_non_ag['edad'] > avg_age_oaxaca_no_non_ag)]

    # Select required columns
    result = result[['folio', 'edad', 'nna01']]

    return result