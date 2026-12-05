import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = pd.DataFrame({'mean_age_all': [n1['edad'].mean()]})
    if len(n2) != 1:
        raise ValueError('scalar_filter n3: scalar branch n2 must return exactly one row, got ' + str(len(n2)))
    n3_scalar = n2['mean_age_all'].item()
    n3 = n1[n1['edad'] > n3_scalar].copy()
    n4 = tables['ii_nna'].copy()
    n5 = n4[(n4['nna01'] == 1.0)].copy()
    n6 = n3.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = pd.DataFrame({'avg_businesses': [n6['nna02'].mean()]})

    return n7