import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_nna'].copy()
    n2 = n1[(n1['nna01'] == 1.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = pd.DataFrame({'avg_age_business_owners': [n4['edad'].mean()]})
    n6 = tables['ii_portad'].copy()
    n7 = tables['ii_in'].copy()
    n8 = n6.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8[(n8['in02a2'] > 0.0)].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n10: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n10_scalar = n5['avg_age_business_owners'].item()
    n10 = n9[n9['edad'] >= n10_scalar].copy()
    n11 = n10[['folio', 'edad', 'ent', 'in02a2']].copy()
    n12 = n11.sort_values('edad', ascending=True, kind='stable')
    n13 = n12.head(11)

    return n13