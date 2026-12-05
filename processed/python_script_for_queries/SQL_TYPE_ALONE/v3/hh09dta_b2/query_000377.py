import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n2.rename(columns={'ls': 'ii_portad.ls'}).merge(n1.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ent'] == 20) & (n3['ah03a'] == 1)].copy()
    n5 = n3[(n3['ent'] == 30) & (n3['ah03a'] == 1)].copy()
    n6 = pd.DataFrame({'avg_val_veracruz': [n5['ah04a_2'].mean()]})
    if len(n6) != 1:
        raise ValueError('scalar_filter n7: scalar branch n6 must return exactly one row, got ' + str(len(n6)))
    n7_scalar = n6['avg_val_veracruz'].item()
    n7 = n4[n4['ah04a_2'] > n7_scalar].copy()
    n8 = n7[['folio', 'ent', 'ah04a_2']].copy()
    n9 = n8.sort_values('ah04a_2', ascending=False, kind='stable')
    n10 = n9.head(3)

    return n10