import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Filter ii_portad for Oaxaca (ent = 20)
    portad_oaxaca = df_portad[df_portad['ent'] == 20.0]

    # Filter ii_in for Amount received directly Other Government Program > 0
    in_other_gov = df_in[df_in['in02a10'] > 0]

    # Filter ii_crh for Bank savings (crh01_1b == 2.0) and Value for money owed credit/loans (crh02_1 == 1.0)
    crh_bank_loan = df_crh[(df_crh['crh01_1b'] == 2.0) & (df_crh['crh02_1'] == 1.0)]

    # Merge the filtered dataframes on 'folio'
    merged = pd.merge(portad_oaxaca, in_other_gov, on='folio', how='inner')
    merged = pd.merge(merged, crh_bank_loan, on='folio', how='inner')

    # Calculate average age
    avg_age = merged['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})