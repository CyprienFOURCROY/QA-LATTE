import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03e'] == 1.0)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(total_electronic_value=('ah04e_2', 'sum'))
    n4 = tables['ii_su'].copy()
    n5 = n4[(n4['su01'] == 1.0)].copy()
    n6 = n5.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['su021'], as_index=False, dropna=True, sort=True).agg(avg_total_plots=('su03', 'mean'), avg_electronic_value=('total_electronic_value', 'mean'), household_count=('folio', 'count'))
    n8 = n7.sort_values('avg_electronic_value', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9