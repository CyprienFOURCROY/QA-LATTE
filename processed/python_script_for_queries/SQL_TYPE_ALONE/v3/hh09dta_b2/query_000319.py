import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[['folio', 'ent']].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n3[(n3['ah03d'] == 1.0)].copy()
    n5 = tables['ii_vlh'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(promedio_asaltos_vehiculo=('vlh18a', 'mean'))
    n9 = pd.DataFrame({'max_promedio_asaltos_por_estado': [n8['promedio_asaltos_vehiculo'].max()]})

    return n9