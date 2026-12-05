import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]

    # Filter households where HHM owns/shares non-ag business (nna01 == 1)
    nna_yes = df_nna[df_nna['nna01'] == 1.0]['folio'].unique()

    # Calculate average value of total debts + interests (crh04_2) for these households
    avg_debt = df_crh[df_crh['folio'].isin(nna_yes)]['crh04_2'].mean()

    # Filter households where HHM produce/sell meat (inr02c == 1) and debts > average
    mask_meat = df_crh['crh04_2'] > avg_debt
    mask_inr02c = (df_crh['crh01_1a'] == 1.0) | (df_crh['crh01_1b'] == 1.0) | (df_crh['crh01_1c'] == 1.0) | (df_crh['crh01_1d'] == 1.0) | (df_crh['crh01_1e'] == 1.0) | (df_crh['crh01_1f'] == 1.0) | (df_crh['crh01_1g'] == 1.0) | (df_crh['crh01_1h'] == 1.0) | (df_crh['crh01_1i'] == 1.0) | (df_crh['crh01_1j'] == 1.0) | (df_crh['crh01_1k'] == 1.0)
    mask_inr02c = mask_inr02c.fillna(False)

    result = df_crh[mask_meat & mask_inr02c][['folio', 'crh04_2']].dropna()

    return result