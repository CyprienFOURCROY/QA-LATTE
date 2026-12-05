import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['edad'] > 40.0)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(cnt=('folio', 'count'))
    n4 = tables['ii_ah'].copy()
    n5 = n4.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(total_elec_value=('ah04e_2', 'sum'), total_wash_value=('ah04f_2', 'sum'))
    n6 = tables['ii_in'].copy()
    n7 = n6.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(total_gov_program_income=('in02a10', 'sum'))
    n8 = n3.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n1.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(hh_members=('edad', 'count'))
    n11 = n9.merge(n10, left_on='folio', right_on='folio', how='inner', sort=False)
    n12 = n11.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_elec_value=('total_elec_value', 'mean'), avg_gov_income=('total_gov_program_income', 'mean'))

    return n12