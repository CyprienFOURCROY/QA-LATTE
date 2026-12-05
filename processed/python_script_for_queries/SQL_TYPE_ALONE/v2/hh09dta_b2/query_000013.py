import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_inr'].copy()
    n2 = n1[(n1['inr02j'] == 3.0)].copy()
    n3 = tables['ii_vlh'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[(n4['vlh07a'] == 3.0)].copy()
    n6 = tables['ii_portad'].copy()
    n7 = n5.rename(columns={'ls': 'ii_inr.ls'}).merge(n6.rename(columns={'ls': 'ii_portad.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n3[(n3['vlh02_1'] == 1.0)].copy()
    n9 = n7[n7['folio'].isin(n8['folio'])].copy()
    n10 = n9[['ent', 'edad']].copy()
    n11 = n10[(n10['edad'] >= 30.0)].copy()
    n12 = n11.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(households_count=('ent', 'count'))
    n13 = pd.DataFrame({'mean_households_per_state': [n12['households_count'].mean()]})
    if len(n13) != 1:
        raise ValueError('scalar_filter n14: scalar branch n13 must return exactly one row, got ' + str(len(n13)))
    n14_scalar = n13['mean_households_per_state'].item()
    n14 = n12[n12['households_count'] > n14_scalar].copy()
    n15 = n14.sort_values('households_count', ascending=False, kind='stable')
    n16 = n15.head(5)

    return n16