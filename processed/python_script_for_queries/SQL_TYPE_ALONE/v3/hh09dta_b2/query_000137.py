import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = n2[(n2['inr02a'] == 1.0)].copy()
    n4 = n1.rename(columns={'ls': 'ii_ah.ls'}).merge(n3.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[(n4['ah04a_1'] == 1.0)].copy()
    n6 = pd.DataFrame({'avg_dairy_house_val': [n5['ah04a_2'].mean()]})
    n7 = n1[(n1['ah03a'] == 1.0)].copy()
    n8 = n7[n7['folio'].isin(n3['folio'])].copy()
    if len(n6) != 1:
        raise ValueError('scalar_filter n9: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n9_scalar = n6['avg_dairy_house_val'].item()
    n9 = n8[n8['ah04a_2'] >= n9_scalar].copy()
    n10 = n9[['folio', 'ah03a', 'ah04a_2']].copy()

    return n10