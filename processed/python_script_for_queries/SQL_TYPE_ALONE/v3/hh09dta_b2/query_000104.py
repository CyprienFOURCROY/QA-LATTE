import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = n1[(n1['crh02_1'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(n_individuals=('ls', 'count'))
    n6 = pd.DataFrame({'max_individuals_per_debted_household': [n5['n_individuals'].max()]})

    return n6