import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_su'].copy()
    n2 = n1[(n1['su01'] == 1)].copy()
    n3 = tables['ii_se'].copy()
    n4 = n3[(n3['se01d'] == 1)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_nna'].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = tables['ii_portad'].copy()
    n9 = n8[['folio', 'ent']].copy()
    n10 = n7.merge(n9, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = n10.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_nna02=('nna02', 'mean'), total_households=('folio', 'count'))
    n12 = n11[(n11['total_households'] > 0)].copy()
    n13 = n12.sort_values('avg_nna02', ascending=False, kind='stable')
    n14 = n13[['ent', 'avg_nna02', 'total_households']].copy()
    n15 = n14.head(5)

    return n15