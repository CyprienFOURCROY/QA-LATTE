import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = n1[(n1['crh02_1'] == 1.0)].copy()
    n3 = n2[['folio']].copy()
    n4 = tables['ii_se'].copy()
    n5 = n4[(n4['se01b'] == 1.0)].copy()
    n6 = n3[n3['folio'].isin(n5['folio'])].copy()
    n7 = tables['ii_portad'].copy()
    n8 = n7[n7['folio'].isin(n6['folio'])].copy()
    n9 = n8.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_edad=('edad', 'mean'))
    n10 = pd.DataFrame({'overall_avg_age': [n9['avg_edad'].mean()]})

    return n10