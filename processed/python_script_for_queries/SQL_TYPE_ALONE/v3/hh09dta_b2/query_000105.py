import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] >= 30.0)].copy()
    n4 = tables['ii_nna'].copy()
    n5 = n4[(n4['nna01'] == 1.0)].copy()
    n6 = tables['ii_crh'].copy()
    n7 = n6[(n6['crh04_1'] == 1.0) & (n6['crh04_2'] > 0.0)].copy()
    n8 = n5.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_total_debt=('crh04_2', 'mean'), n_qualifying_households=('folio', 'count'))
    n11 = n10.sort_values('avg_total_debt', ascending=False, kind='stable')
    n12 = n11.head(10)

    return n12