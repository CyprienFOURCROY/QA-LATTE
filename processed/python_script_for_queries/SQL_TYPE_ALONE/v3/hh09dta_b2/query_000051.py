import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n1[(n1['rel'] == 20.0)].copy()
    n5 = n2[(n2['inr02a'] == 1.0)].copy()
    n6 = n3[(n3['ah03a'] == 1.0)].copy()
    n7 = n4.rename(columns={'ls': 'ii_portad.ls'}).merge(n5.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[n7['folio'].isin(n6['folio'])].copy()
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households=('folio', 'count'), avg_age=('edad', 'mean'))
    n10 = n9[(n9['n_households'] >= 5)].copy()
    n11 = n10.sort_values('avg_age', ascending=False, kind='stable')
    n12 = n11.head(5)
    n13 = n12[['ent', 'avg_age', 'n_households']].copy()

    return n13