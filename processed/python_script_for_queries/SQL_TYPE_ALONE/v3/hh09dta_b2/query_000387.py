import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n2[(n2['ah03a'] == 1.0)].copy()
    n4 = n3[['folio']].copy()
    n5 = n1[n1['folio'].isin(n4['folio'])].copy()
    n6 = pd.DataFrame({'avg_age_homeowners': [n5['edad'].mean()]})
    if len(n6) != 1:
        raise ValueError('scalar_filter n7: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n7_scalar = n6['avg_age_homeowners'].item()
    n7 = n1[n1['edad'] > n7_scalar].copy()

    return n7