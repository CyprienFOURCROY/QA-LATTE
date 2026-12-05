import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(max_age_per_hh=('edad', 'max'))
    n3 = tables['ii_vlh'].copy()
    n4 = n3[(n3['vlh08a'] == 1.0)].copy()
    n5 = n2[n2['folio'].isin(n4['folio'])].copy()
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_max_age_per_hh=('max_age_per_hh', 'mean'))
    n7 = n6.sort_values('avg_max_age_per_hh', ascending=False, kind='stable')
    n8 = n7.head(5)

    return n8