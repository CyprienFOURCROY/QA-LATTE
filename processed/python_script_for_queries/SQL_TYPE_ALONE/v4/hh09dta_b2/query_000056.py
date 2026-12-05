import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = tables['ii_se'].copy()
    n4 = tables['ii_inr'].copy()
    n5 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['inr02d'] == 1.0)].copy()
    n9 = n8.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(total_households=('folio', 'count'), recorded_debt_status=('crh03_1', 'count'), borrowed_households=('se05_1a', 'count'))
    n10 = n9.sort_values('recorded_debt_status', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11