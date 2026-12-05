import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_vlh'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 9) & (n5['vlh04'].isin([1, 2])) & (n5['crh02_1'] == 1)].copy()
    n7 = pd.DataFrame({'avg_safe_df_debt': [n6['crh02_2'].mean()]})
    n8 = n5[(n5['vlh04'].isin([3, 4])) & (n5['crh02_1'] == 1)].copy()
    if len(n7) != 1:
        raise ValueError('scalar_filter n9: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n9_scalar = n7['avg_safe_df_debt'].item()
    n9 = n8[n8['crh02_2'] > n9_scalar].copy()
    n10 = n9[['folio', 'ent', 'vlh04', 'crh02_2']].copy()

    return n10