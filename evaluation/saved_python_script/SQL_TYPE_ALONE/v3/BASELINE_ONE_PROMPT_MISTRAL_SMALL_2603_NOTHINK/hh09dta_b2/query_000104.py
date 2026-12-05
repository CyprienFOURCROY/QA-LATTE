import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households where crh02_1 is "Value" (1)
    households_with_debt = df_crh[df_crh['crh02_1'] == 1.0]

    # Get the folio of these households
    folio_with_debt = households_with_debt['folio'].unique()

    # Filter portad to get individuals in these households
    individuals_in_debt_households = df_portad[df_portad['folio'].isin(folio_with_debt)]

    # Count the number of interviewed persons per household with debt
    max_interviewed = individuals_in_debt_households.groupby('folio').size().max()

    return pd.DataFrame({"max_interviewed": [max_interviewed]})