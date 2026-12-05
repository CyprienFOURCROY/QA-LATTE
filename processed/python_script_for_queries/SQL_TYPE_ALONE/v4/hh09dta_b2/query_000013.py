import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = n1[(n1['se01d'] == 1)].copy()
    n3 = tables['ii_nna'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = tables['ii_su'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = tables['ii_portad'].copy()
    n8 = n6.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8[['ent', 'nna02', 'su03']].copy()
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_nna02=('nna02', 'mean'), avg_su03=('su03', 'mean'))
    n11 = n10[(n10['avg_su03'] > 1.0)].copy()
    n12 = n11.sort_values('avg_nna02', ascending=False, kind='stable')
    n13 = n12.head(5)

    return n13