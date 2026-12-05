import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_nna'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ah03d'] == 1.0) & (n5['nna01'] == 1.0)].copy()
    n7 = n6.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(avg_nna02_hh=('nna02', 'mean'))
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(state_avg_nna02=('avg_nna02_hh', 'mean'), qualifying_households=('folio', 'count'))

    return n8