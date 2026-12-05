import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_crh'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20) & (n5['crh03_1'] == 1) & (n5['ah03d'] == 1)].copy()
    n7 = n6.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(household_debt_amount=('crh03_2', 'max'))
    n8 = pd.DataFrame({'mean_debt_paid': [n7['household_debt_amount'].mean()]})

    return n8