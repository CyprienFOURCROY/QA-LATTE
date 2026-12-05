import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = n1[(n1['se01d'] == 1.0)].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[(n4['crh03_2'] > 0.0)].copy()
    n6 = pd.DataFrame({'avg_disaster_debt_payment': [n5['crh03_2'].mean()]})
    n7 = tables['ii_crh'].copy()
    n8 = tables['ii_portad'].copy()
    n9 = n7.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9[(n9['crh01_1b'] == 2.0)].copy()
    if len(n6) != 1:
        raise ValueError('scalar_filter n11: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n11_scalar = n6['avg_disaster_debt_payment'].item()
    n11 = n10[n10['crh03_2'] >= n11_scalar].copy()
    n12 = n11[['folio', 'edad', 'ent', 'crh03_2']].copy()
    n13 = n12.sort_values('crh03_2', ascending=False, kind='stable')
    n14 = n13.head(10)

    return n14