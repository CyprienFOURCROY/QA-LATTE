import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = n1[(n1['crh02_1'] == 1.0)].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n3[(n3['crh03_1'] == 1.0)].copy()
    n5 = pd.DataFrame({'avg_paid_debt': [n4['crh03_2'].mean()]})
    if len(n5) != 1:
        raise ValueError('scalar_filter n6: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n6_scalar = n5['avg_paid_debt'].item()
    n6 = n2[n2['crh02_2'] > n6_scalar].copy()
    n7 = n6[['folio', 'crh02_1', 'crh02_2', 'crh03_1', 'crh03_2']].copy()
    n8 = n7.sort_values('crh02_2', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9