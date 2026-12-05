import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = tables['ii_inr'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['inr02g'] == 1.0)].copy()
    n7 = pd.DataFrame({'avg_furniture_seller_age': [n6['edad'].mean()]})
    n8 = n5[(n5['vlh01b'] == 1.0)].copy()
    if len(n7) != 1:
        raise ValueError('scalar_filter n9: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n9_scalar = n7['avg_furniture_seller_age'].item()
    n9 = n8[n8['edad'] > n9_scalar].copy()
    n10 = n9[['folio', 'edad', 'vlh01b', 'inr02g']].copy()
    n11 = n10.sort_values('edad', ascending=False, kind='stable')
    n12 = n11.head(4)

    return n12