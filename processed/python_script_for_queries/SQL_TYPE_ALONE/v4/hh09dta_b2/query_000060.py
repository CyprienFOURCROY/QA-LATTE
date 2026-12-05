import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = tables['ii_vlh'].copy()
    n4 = n3[(n3['vlh14a'] == 3)].copy()
    n5 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(households_with_business_count=('nna02', 'count'), total_households=('folio', 'count'))
    n8 = n7.sort_values('total_households', ascending=False, kind='stable')

    return n8