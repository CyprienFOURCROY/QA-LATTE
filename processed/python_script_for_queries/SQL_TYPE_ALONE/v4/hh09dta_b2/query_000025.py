import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_ah'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_se'].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['se05_1i'] == 9) & (n7['ah04b_2'] > 0)].copy()
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(total_nna02=('nna02', 'sum'), avg_ah04b_2=('ah04b_2', 'mean'), count_households=('folio', 'count'))
    n10 = n9[(n9['count_households'] > 5) & (n9['avg_ah04b_2'] > 50000)].copy()
    n11 = n10.sort_values('total_nna02', ascending=False, kind='stable')

    return n11