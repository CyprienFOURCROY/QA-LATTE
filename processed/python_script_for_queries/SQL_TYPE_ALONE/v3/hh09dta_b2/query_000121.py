import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03d'] == 1)].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n3[(n3['crh02_1'] == 1)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_portad'].copy()
    n7 = n5.rename(columns={'ls': 'ii_ah.ls'}).merge(n6.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_debt=('crh02_2', 'mean'))
    n9 = n8[(n8['avg_debt'] > 5000)].copy()
    n10 = n9.sort_values('avg_debt', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11