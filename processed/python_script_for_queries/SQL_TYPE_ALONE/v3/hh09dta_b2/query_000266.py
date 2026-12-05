import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['rel'] == 20.0)].copy()
    n3 = n2[['folio', 'ent']].copy()
    n4 = tables['ii_crh'].copy()
    n5 = n4[(n4['crh02_1'] != 2.0)].copy()
    n6 = n5.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_total_debt=('crh04_2', 'mean'), hh_count=('folio', 'count'))
    n8 = n7[(n7['avg_total_debt'] > 5000.0) & (n7['hh_count'] >= 10.0)].copy()
    n9 = n8.sort_values('avg_total_debt', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10