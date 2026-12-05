import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_se'].copy()
    n3 = n2[(n2['se01d'] == 1)].copy()
    n4 = n1.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = tables['ii_vlh'].copy()
    n6 = n5[(n5['vlh12a'] == 1)].copy()
    n7 = n4.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['ent'] == 20)].copy()
    n9 = pd.DataFrame({'avg_edad': [n1['edad'].mean()]})
    if len(n9) != 1:
        raise ValueError('scalar_filter n10: scalar branch n9 must return exactly one row, got ' + str(len(n9)))
    n10_scalar = n9['avg_edad'].item()
    n10 = n8[n8['edad'] > n10_scalar].copy()
    n11 = pd.DataFrame({'mean_age_filtered': [n10['edad'].mean()]})

    return n11