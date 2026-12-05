import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(hh_debt=('crh02_2', 'max'))
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_debt=('hh_debt', 'mean'))
    n6 = n5.sort_values('avg_hh_debt', ascending=False, kind='stable')
    n7 = n6.head(10)

    return n7