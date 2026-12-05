import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = n1[(n1['vlh04'].isin([3, 4]))].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n3[(n3['ah03e'] == 1)].copy()
    n5 = n4.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(has_electronic_device=('folio', 'count'))
    n6 = n2[n2['folio'].isin(n5['folio'])].copy()
    n7 = tables['ii_portad'].copy()
    n8 = n7.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(household_members=('folio', 'count'))
    n9 = n6.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_robbery_count=('vlh13', 'mean'))
    n11 = n10.sort_values('avg_robbery_count', ascending=False, kind='stable')
    n12 = n11.head(3)

    return n12