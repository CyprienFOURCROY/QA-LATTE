import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ls'] == '01')].copy()
    n3 = tables['ii_nna'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[(n4['nna01'] == 1)].copy()
    n6 = pd.DataFrame({'avg_age_business_owners': [n5['edad'].mean()]})
    if len(n6) != 1:
        raise ValueError('scalar_filter n7: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n7_scalar = n6['avg_age_business_owners'].item()
    n7 = n4[n4['edad'] > n7_scalar].copy()
    n8 = n7[['folio', 'ent']].copy()

    return n8