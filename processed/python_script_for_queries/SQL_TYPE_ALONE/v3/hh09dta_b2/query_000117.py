import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = n1[(n1['crh02_1'] == 1)].copy()
    n3 = pd.DataFrame({'avg_debt_indebted': [n2['crh02_2'].mean()]})
    n4 = tables['ii_portad'].copy()
    n5 = tables['ii_crh'].copy()
    n6 = n5[(n5['crh02_1'] == 1)].copy()
    n7 = n4.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    if len(n3) != 1:
        raise ValueError('scalar_filter n8: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n8_scalar = n3['avg_debt_indebted'].item()
    n8 = n7[n7['crh02_2'] > n8_scalar].copy()
    n9 = n8[['folio', 'ent', 'crh02_2']].copy()
    n10 = n9.sort_values('crh02_2', ascending=False, kind='stable')
    n11 = n10.head(10)

    return n11