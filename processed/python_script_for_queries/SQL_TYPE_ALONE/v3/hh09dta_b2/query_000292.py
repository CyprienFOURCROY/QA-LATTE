import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ent'] == 20)].copy()
    n5 = pd.DataFrame({'avg_edad_oaxaca': [n4['edad'].mean()]})
    if len(n5) != 1:
        raise ValueError('scalar_filter n6: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n6_scalar = n5['avg_edad_oaxaca'].item()
    n6 = n4[n4['edad'] > n6_scalar].copy()
    n7 = n6.sort_values('edad', ascending=False, kind='stable')
    n8 = n7.head(11)

    return n8