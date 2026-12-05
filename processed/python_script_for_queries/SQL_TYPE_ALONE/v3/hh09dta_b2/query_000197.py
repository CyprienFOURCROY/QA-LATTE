import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = n1[(n1['crh02_1'] == 1.0)].copy()
    n3 = pd.DataFrame({'avg_total_debt': [n2['crh04_2'].mean()]})
    n4 = tables['ii_crh'].copy()
    n5 = n4[(n4['crh02_1'] == 1.0)].copy()
    if len(n3) != 1:
        raise ValueError('scalar_filter n6: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n6_scalar = n3['avg_total_debt'].item()
    n6 = n5[n5['crh04_2'] > n6_scalar].copy()
    n7 = tables['ii_portad'].copy()
    n8 = n6.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8[['folio', 'ent', 'crh04_2']].copy()
    n10 = n9.sort_values('crh04_2', ascending=False, kind='stable')
    n11 = n10.head(10)

    return n11