import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n2[(n2['ah04f_1'] == 1)].copy()
    n4 = tables['ii_inr'].copy()
    n5 = n4[(n4['inr02f'] == 1)].copy()
    n6 = tables['ii_in'].copy()
    n7 = n6[(n6['in02a2'] > 0)].copy()
    n8 = tables['ii_nna'].copy()
    n9 = n8[(n8['nna02'] >= 1)].copy()
    n10 = n1.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = n10.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n12 = n11.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n13 = n12.merge(n9, left_on='folio', right_on='folio', how='inner', sort=False)
    n14 = n13.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'))
    n15 = n14[(n14['n_households'] >= 2)].copy()
    n16 = n15.sort_values('n_households', ascending=False, kind='stable')
    n17 = n16.head(10)

    return n17