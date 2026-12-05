import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_in'].copy()
    n2 = tables['ii_portad'].copy()
    n3 = n2.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(n_individuals=('edad', 'count'))
    n4 = n1.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(hh_gov_program_total=('in02a10', 'sum'))
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_hh_gov_program_total=('hh_gov_program_total', 'mean'), n_households=('hh_gov_program_total', 'count'))
    n7 = n6.sort_values('avg_hh_gov_program_total', ascending=False, kind='stable')
    n8 = n7.head(5)

    return n8