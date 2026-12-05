import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_in'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['in03a'] == 1)].copy()
    n5 = pd.DataFrame({'avg_age_milk': [n4['edad'].mean()]})
    n6 = tables['ii_portad'].copy()
    n7 = tables['ii_in'].copy()
    n8 = n6.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8[(n8['in03a'] == 3)].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n10: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n10_scalar = n5['avg_age_milk'].item()
    n10 = n9[n9['edad'] > n10_scalar].copy()
    n11 = n10[['folio', 'ls', 'edad', 'in03a']].copy()

    return n11