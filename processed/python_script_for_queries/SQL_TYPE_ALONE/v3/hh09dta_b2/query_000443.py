import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ls'] == '01')].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n3[(n3['crh02_1'] == 1.0) & (n3['crh04_1'] == 1.0)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_ah'].copy()
    n7 = n6[(n6['ls'] == 1.0) & (n6['ah03d'] == 1.0)].copy()
    n8 = n5.rename(columns={'ls': 'ii_portad.ls'}).merge(n7.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_debt=('crh04_2', 'mean'), hh_count=('folio', 'count'))
    n10 = n9[(n9['hh_count'] >= 5)].copy()
    n11 = n10[['ent', 'avg_debt']].copy()
    n12 = n11.sort_values('avg_debt', ascending=False, kind='stable')

    return n12