import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Filter households where HHM owns living house (ah03a = 1)
    owns_house = df_ah[df_ah['ah03a'] == 1.0]

    # Filter households that did not incur debts in the last 12 months (crh02_1 = 2)
    no_debts = df_crh[df_crh['crh02_1'] == 2.0]

    # Merge the three conditions on 'folio'
    merged = oaxaca_households.merge(owns_house[['folio']], on='folio', how='inner')
    merged = merged.merge(no_debts[['folio']], on='folio', how='inner')

    # Calculate average age
    avg_age = merged['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})