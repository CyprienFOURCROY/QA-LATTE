import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20)].copy()
    n3 = tables['ii_su'].copy()
    n4 = n3[(n3['su01'] == 1)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_ah'].copy()
    n7 = n5.rename(columns={'ls': 'ii_portad.ls'}).merge(n6.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['ah03a'] == 3)].copy()
    n9 = n8.groupby(['ah03d'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), n_households=('folio', 'count'))
    n10 = n9.sort_values('avg_age', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11