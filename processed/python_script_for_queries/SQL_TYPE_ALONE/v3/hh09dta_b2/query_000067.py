import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = n1[(n1['se05_1a'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3[n3['folio'].isin(n2['folio'])].copy()
    n5 = pd.DataFrame({'avg_age_borrowed': [n4['edad'].mean()]})
    n6 = tables['ii_portad'].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n7: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n7_scalar = n5['avg_age_borrowed'].item()
    n7 = n6[n6['edad'] > n7_scalar].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(individual_count=('edad', 'count'))
    n9 = n8.sort_values('individual_count', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10