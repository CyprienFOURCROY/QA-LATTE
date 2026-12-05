import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20.0)].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n2.rename(columns={'ls': 'ii_portad.ls'}).merge(n3.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[(n4['ah03a'] == 1.0)].copy()
    n6 = tables['ii_inr'].copy()
    n7 = n2.rename(columns={'ls': 'ii_portad.ls'}).merge(n6.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['inr02a'] == 1.0)].copy()
    n9 = n8.merge(n3.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9[(n9['ah03a'] == 1.0)].copy()
    n11 = pd.DataFrame({'avg_dairy_hv': [n10['ah04a_2'].mean()]})
    if len(n11) != 1:
        raise ValueError('scalar_filter n12: scalar branch n11 must return exactly one row, got ' + str(len(n11)))
    n12_scalar = n11['avg_dairy_hv'].item()
    n12 = n5[n5['ah04a_2'] < n12_scalar].copy()
    n13 = n12[['folio', 'edad', 'ah04a_2']].copy()

    return n13