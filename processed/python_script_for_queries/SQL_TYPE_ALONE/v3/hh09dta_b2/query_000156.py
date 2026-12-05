import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n2[(n2['vlh04'].isin([3, 4]))].copy()
    n4 = tables['ii_in'].copy()
    n5 = n4[(n4['in03a'] == 1)].copy()
    n6 = n1.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_unsafe_with_milk=('folio', 'count'))
    n9 = n1.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(total_hh=('folio', 'count'))
    n10 = n9.merge(n8, left_on='ent', right_on='ent', how='left', sort=False)
    n11 = n10[(n10['total_hh'] >= 100)].copy()
    n12 = n11[['ent', 'total_hh', 'n_unsafe_with_milk']].copy()
    n13 = n12.sort_values('n_unsafe_with_milk', ascending=False, kind='stable')
    n14 = n13.head(5)

    return n14