import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_su'].copy()
    n3 = tables['ii_in'].copy()
    n4 = tables['ii_crh'].copy()
    n5 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['su021'] == 1) & (n7['in01i_1'] == 1) & (n7['crh03_1'] == 1)].copy()
    n9 = n7[(n7['crh03_1'] == 1)].copy()
    n10 = pd.DataFrame({'avg_debt_payment': [n9['crh03_2'].mean()]})
    if len(n10) != 1:
        raise ValueError('scalar_filter n11: scalar branch n10 must return exactly one row, got ' + str(len(n10)))
    n11_scalar = n10['avg_debt_payment'].item()
    n11 = n8[n8['crh03_2'] < n11_scalar].copy()
    n12 = n11[['folio', 'edad']].copy()

    return n12