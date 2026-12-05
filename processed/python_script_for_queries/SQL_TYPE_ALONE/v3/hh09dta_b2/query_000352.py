import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['inr02a'] == 3.0)].copy()
    n5 = pd.DataFrame({'avg_age_no_dairy': [n4['edad'].mean()]})
    n6 = tables['ii_portad'].copy()
    n7 = tables['ii_inr'].copy()
    n8 = n6.rename(columns={'ls': 'ii_portad.ls'}).merge(n7.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8[(n8['inr02a'] == 1.0)].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n10: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n10_scalar = n5['avg_age_no_dairy'].item()
    n10 = n9[n9['edad'] > n10_scalar].copy()

    return n10