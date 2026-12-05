import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ent'] == 9.0) & (n3['ah03a'] == 1.0)].copy()
    n5 = pd.DataFrame({'avg_cdmx_house_val': [n4['ah04a_2'].mean()]})
    n6 = n3[(n3['ent'] == 20.0) & (n3['ah03a'] == 1.0)].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n7: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n7_scalar = n5['avg_cdmx_house_val'].item()
    n7 = n6[n6['ah04a_2'] > n7_scalar].copy()
    n8 = n7[['folio', 'ent', 'ah04a_2']].copy()

    return n8