import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_ah'].copy()
    n5 = n3.rename(columns={'ls': 'ii_portad.ls'}).merge(n4.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ent'] == 20) & (n5['vlh04'].isin([3, 4])) & (n5['ah03a'] == 1)].copy()
    n7 = pd.DataFrame({'global_avg_house_value': [n6['ah04a_2'].mean()]})
    if len(n7) != 1:
        raise ValueError('scalar_filter n8: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n8_scalar = n7['global_avg_house_value'].item()
    n8 = n6[n6['ah04a_2'] > n8_scalar].copy()
    n9 = n8[['folio', 'ii_ah.ls', 'ah04a_2']].copy()

    return n9