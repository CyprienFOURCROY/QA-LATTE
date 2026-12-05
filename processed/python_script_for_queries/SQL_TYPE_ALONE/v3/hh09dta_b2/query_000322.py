import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 15.0)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_edad_mex=('edad', 'mean'))
    n4 = tables['ii_portad'].copy()
    n5 = n4[(n4['ent'] != 15.0)].copy()
    n6 = n5.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_edad_hh=('edad', 'mean'))
    n8 = pd.DataFrame({'global_avg_edad_mex': [n3['avg_edad_mex'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n7: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n7_scalar = n8['global_avg_edad_mex'].item()
    n7 = n6[n6['avg_edad_hh'] > n7_scalar].copy()
    n9 = n7[['folio', 'avg_edad_hh']].copy()

    return n9