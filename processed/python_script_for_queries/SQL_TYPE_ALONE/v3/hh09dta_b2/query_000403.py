import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20.0)].copy()
    n3 = pd.DataFrame({'avg_age_oaxaca': [n2['edad'].mean()]})
    n4 = tables['ii_nna'].copy()
    n5 = n4[(n4['nna01'] == 1.0)].copy()
    n6 = tables['ii_crh'].copy()
    n7 = n6[(n6['crh02_1'] == 1.0)].copy()
    n8 = n5.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n2.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    if len(n3) != 1:
        raise ValueError('scalar_filter n10: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n10_scalar = n3['avg_age_oaxaca'].item()
    n10 = n9[n9['edad'] > n10_scalar].copy()
    n11 = pd.DataFrame({'target_avg_age': [n10['edad'].mean()]})

    return n11