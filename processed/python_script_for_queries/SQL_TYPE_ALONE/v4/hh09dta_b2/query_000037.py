import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_nna'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_inr'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_vlh'].copy()
    n7 = n5.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = tables['ii_ah'].copy()
    n9 = n7.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9[(n9['nna01'] == 1) & (n9['inr02e'] == 1) & (n9['vlh05'] == 1) & (n9['ah03b'] == 1)].copy()
    n11 = n10.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_qualified_households=('folio', 'count'), avg_other_house_value=('ah04b_2', 'mean'))
    n12 = n11[(n11['n_qualified_households'] >= 1)].copy()
    n13 = n12[['ent', 'n_qualified_households', 'avg_other_house_value']].copy()

    return n13