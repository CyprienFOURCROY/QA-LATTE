import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_in'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = pd.DataFrame({'global_avg_age': [n1['edad'].mean()]})
    if len(n6) != 1:
        raise ValueError('scalar_filter n7: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n7_scalar = n6['global_avg_age'].item()
    n7 = n5[n5['edad'] > n7_scalar].copy()
    n8 = n7.groupby(['ent', 'in01a3_1'], as_index=False, dropna=True, sort=True).agg(avg_nna02=('nna02', 'mean'))
    n9 = n8.sort_values('avg_nna02', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10