import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] > 65)].copy()
    n3 = n2[['folio', 'ent']].copy()
    n4 = n3.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(n_portad=('folio', 'count'))
    n5 = tables['ii_in'].copy()
    n6 = n5[(n5['in02a10'] > 0)].copy()
    n7 = n6[['folio']].copy()
    n8 = n4[n4['folio'].isin(n7['folio'])].copy()
    n9 = tables['ii_crh'].copy()
    n10 = n9[(n9['crh03_1'] == 1)].copy()
    n11 = n10[['folio', 'crh03_2']].copy()
    n12 = n8.merge(n11, left_on='folio', right_on='folio', how='inner', sort=False)
    n13 = n12.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_debt_paid=('crh03_2', 'mean'))
    n14 = n13.sort_values('avg_debt_paid', ascending=False, kind='stable')
    n15 = n14.head(5)

    return n15