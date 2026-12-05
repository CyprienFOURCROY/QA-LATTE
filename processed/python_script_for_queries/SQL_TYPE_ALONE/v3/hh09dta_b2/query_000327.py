import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['rel'] == 20.0)].copy()
    n3 = tables['ii_portad'].copy()
    n4 = n3[(n3['rel'] == 20.0)].copy()
    n5 = pd.DataFrame({'avg_edad_all': [n4['edad'].mean()]})
    n6 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(max_household_edad=('edad', 'max'))
    if len(n5) != 1:
        raise ValueError('scalar_filter n7: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n7_scalar = n5['avg_edad_all'].item()
    n7 = n6[n6['max_household_edad'] > n7_scalar].copy()
    n8 = tables['ii_vlh'].copy()
    n9 = n8[(n8['vlh10a'] == 1.0)].copy()
    n10 = n7[n7['folio'].isin(n9['folio'])].copy()
    n11 = tables['ii_in'].copy()
    n12 = n10.merge(n11, left_on='folio', right_on='folio', how='inner', sort=False)
    n13 = pd.DataFrame({'avg_other_gov_program_income': [n12['in02a10'].mean()]})

    return n13