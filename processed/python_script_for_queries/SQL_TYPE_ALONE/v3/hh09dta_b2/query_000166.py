import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = tables['ii_vlh'].copy()
    n4 = n2[(n2['inr05a_1'] == 1.0)].copy()
    n5 = n3[(n3['vlh08a'] == 1.0)].copy()
    n6 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n4.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), n_households=('folio', 'count'))
    n9 = n8[(n8['n_households'] >= 2)].copy()
    n10 = n9.sort_values('avg_age', ascending=False, kind='stable')
    n11 = n10[['ent', 'avg_age', 'n_households']].copy()
    n12 = n11.head(5)

    return n12