import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_edad_per_hh=('edad', 'mean'))
    n3 = tables['ii_inr'].copy()
    n4 = tables['ii_su'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['su01'] == 1)].copy()
    n7 = n2.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7[(n7['inr02a'] == 1)].copy()
    n9 = pd.DataFrame({'mean_age_dairy_farmers': [n8['avg_edad_per_hh'].mean()]})

    return n9