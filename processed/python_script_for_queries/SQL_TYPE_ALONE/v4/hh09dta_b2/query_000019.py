import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_se'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_ah'].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = tables['ii_vlh'].copy()
    n9 = n7.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9[(n9['se05_1a'] == 1) & (n9['ah03d'] == 1) & (n9['vlh01l'].isin([1, 2])) & (n9['nna01'] == 1)].copy()
    n11 = n10.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_nna02_by_ent=('nna02', 'mean'))
    n12 = pd.DataFrame({'global_avg_nna02': [n10['nna02'].mean()]})
    if len(n12) != 1:
        raise ValueError('scalar_filter n13: scalar branch n12 must return exactly one row, got ' + str(len(n12)))
    n13_scalar = n12['global_avg_nna02'].item()
    n13 = n11[n11['avg_nna02_by_ent'] > n13_scalar].copy()
    n14 = n13.sort_values('avg_nna02_by_ent', ascending=False, kind='stable')
    n15 = n14.head(5)

    return n15