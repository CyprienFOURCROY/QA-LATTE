import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_edad=('edad', 'mean'))
    n3 = tables['ii_inr'].copy()
    n4 = n3[(n3['inr02a'] == 1.0)].copy()
    n5 = n4.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(n_dairy=('ls', 'count'))
    n6 = n2.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = tables['ii_crh'].copy()
    n8 = n7[(n7['crh02_1'] == 1.0)].copy()
    n9 = n8[['folio', 'crh02_2']].copy()
    n10 = n6.merge(n9, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = n10.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_debt=('crh02_2', 'mean'), avg_age=('avg_edad', 'mean'))
    n12 = n11.sort_values('avg_debt', ascending=False, kind='stable')

    return n12