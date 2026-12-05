import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_nna'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = pd.DataFrame({'avg_nna02': [n4['nna02'].mean()]})
    if len(n6) != 1:
        raise ValueError('scalar_filter n7: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n7_scalar = n6['avg_nna02'].item()
    n7 = n5[n5['nna02'] > n7_scalar].copy()
    n8 = n7[(n7['vlh14a'] == 1)].copy()
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(count_folio=('folio', 'count'))
    n10 = n9.sort_values('count_folio', ascending=False, kind='stable')

    return n10