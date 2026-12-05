import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n1.rename(columns={'ls': 'ii_ah.ls'}).merge(n2.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ent'] == 20) & (n3['ah04a_2'] > 0)].copy()
    n5 = pd.DataFrame({'avg_house_val_oax': [n4['ah04a_2'].mean()]})
    n6 = tables['ii_ah'].copy()
    n7 = tables['ii_portad'].copy()
    n8 = n6.rename(columns={'ls': 'ii_ah.ls'}).merge(n7.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8[(n8['ent'] == 20) & (n8['ah04a_2'] > 0)].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n10: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n10_scalar = n5['avg_house_val_oax'].item()
    n10 = n9[n9['ah04a_2'] > n10_scalar].copy()
    n11 = n10[['folio', 'ah04a_2', 'ent']].copy()

    return n11