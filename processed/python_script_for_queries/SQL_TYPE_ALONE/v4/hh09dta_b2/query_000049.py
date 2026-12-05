import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = tables['ii_vlh'].copy()
    n4 = tables['ii_in'].copy()
    n5 = n4[(n4['in01b_1'] == 1.0)].copy()
    n6 = n1.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8[(n8['vlh03'] >= 0.0) & (n8['nna02'] >= 1.0)].copy()
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age_arrival=('vlh03', 'mean'), total_businesses=('nna02', 'sum'))
    n11 = n10[(n10['avg_age_arrival'] < 60.0) & (n10['total_businesses'] > 0.0)].copy()
    n12 = n11.sort_values('total_businesses', ascending=False, kind='stable')
    n13 = n12.head(10)

    return n13