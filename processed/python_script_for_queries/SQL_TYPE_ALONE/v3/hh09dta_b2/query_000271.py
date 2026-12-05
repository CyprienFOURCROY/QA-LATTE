import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_state_age=('edad', 'mean'))
    n5 = n4[(n4['avg_state_age'] > 45)].copy()
    n6 = n5[['ent']].copy()
    n7 = n3[n3['ent'].isin(n6['ent'])].copy()
    n8 = n7[(n7['nna01'] == 1)].copy()
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(nna_households=('folio', 'count'))
    n10 = n9.sort_values('nna_households', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11