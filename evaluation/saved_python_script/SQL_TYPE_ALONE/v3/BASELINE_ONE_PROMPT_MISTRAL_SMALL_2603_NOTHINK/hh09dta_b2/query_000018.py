import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]['folio'].unique()

    # Filter households that lost house due to natural disaster (se01d = 1)
    se01d_yes = df_se[df_se['se01d'] == 1.0]['folio'].unique()

    # Filter households that have credit/loan debt (crh02_1 = 1)
    crh02_1_value = df_crh[df_crh['crh02_1'] == 1.0]['folio'].unique()

    # Find intersection of all three conditions
    target_folios = set(oaxaca_households) & set(se01d_yes) & set(crh02_1_value)

    # Filter the credit/loan table for these households and get the value
    filtered_crh = df_crh[df_crh['folio'].isin(target_folios)]
    avg_value = filtered_crh['crh02_2'].mean()
    num_households = len(filtered_crh)

    return pd.DataFrame({
        "average_credit_value": [avg_value],
        "num_households": [num_households]
    })