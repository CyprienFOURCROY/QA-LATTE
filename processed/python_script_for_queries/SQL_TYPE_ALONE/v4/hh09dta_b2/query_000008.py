import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_crh'].copy()
    n2 = n1[(n1['crh02_1'] == 1)].copy()
    n3 = tables['ii_nna'].copy()
    n4 = n3[(n3['nna01'] == 2)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_se'].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = tables['ii_portad'].copy()
    n9 = n7.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(total_households=('folio', 'count'), n_disease_affectee_recorded=('se03ba_1', 'count'))
    n11 = n10.sort_values('total_households', ascending=False, kind='stable')
    n12 = n11.head(5)

    return n12