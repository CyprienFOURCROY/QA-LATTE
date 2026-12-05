import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_se'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20)].copy()
    n7 = pd.DataFrame({'oaxaca_mean_age': [n6['edad'].mean()]})
    n8 = n5[(n5['ent'] == 20) & (n5['vlh08a'] == 1) & (n5['se01d'] == 3)].copy()
    if len(n7) != 1:
        raise ValueError('scalar_filter n9: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n9_scalar = n7['oaxaca_mean_age'].item()
    n9 = n8[n8['edad'] > n9_scalar].copy()
    n10 = pd.DataFrame({'filtered_avg_age': [n9['edad'].mean()]})

    return n10