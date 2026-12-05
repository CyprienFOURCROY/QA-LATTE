import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = n1[(n1['se01d'] == 1.0)].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n3[n3['folio'].isin(n2['folio'])].copy()
    n5 = tables['ii_portad'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_total_debt=('crh04_2', 'max'))
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_debt_by_state=('hh_total_debt', 'mean'))
    n9 = n8.sort_values('avg_debt_by_state', ascending=False, kind='stable')
    n10 = n9.head(10)

    return n10