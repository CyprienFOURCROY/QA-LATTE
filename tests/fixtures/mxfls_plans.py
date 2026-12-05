"""Hand-written MxFLS plans covering every bias and operation (used by tests)."""
def scan(i, t): return {"id": i, "operation": "scan", "table": t}
def flt(i, inp, *conds): return {"id": i, "operation": "filter", "input": inp, "conditions": [{"column": c, "operator": o, "value": v} for c, o, v in conds]}
def gb(i, inp, by, *aggs): return {"id": i, "operation": "groupby", "input": inp, "by": by, "aggregations": [{"column": c, "function": f, "alias": a} for c, f, a in aggs]}
def join(i, l, r, lk="folio", rk="folio", how="inner"): return {"id": i, "operation": "join", "left_input": l, "right_input": r, "left_on": lk, "right_on": rk, "join_type": how}
def sort(i, inp, by, asc=False): return {"id": i, "operation": "sort", "input": inp, "by": by, "ascending": asc}
def limit(i, inp, n): return {"id": i, "operation": "limit", "input": inp, "n": n}
def sel(i, inp, cols): return {"id": i, "operation": "select", "input": inp, "columns": cols}
def ex(i, op, l, r, lk, rk): return {"id": i, "operation": op, "left_input": l, "right_input": r, "left_on": lk, "right_on": rk}
def P(*nodes): return {"nodes": list(nodes), "output": nodes[-1]["id"]}

PLANS = {
 "having": P(scan("n1","ii_vlh"), scan("n2","ii_portad"), join("n3","n1","n2"),
             flt("n4","n3",("vlh08a","=",1)), gb("n5","n4",["ent"],("folio","count","n_robbery_known")),
             flt("n6","n5",("n_robbery_known",">=",5)), sort("n7","n6","n_robbery_known")),
 "scalar_filter": P(scan("n1","ii_portad"), gb("n2","n1",[],("edad","mean","avg_age")),
             {"id":"n3","operation":"scalar_filter","input":"n1","column":"edad","operator":">","scalar_input":"n2","scalar_column":"avg_age"},
             scan("n4","ii_vlh"), join("n5","n3","n4"), flt("n6","n5",("vlh04","in",[3,4])),
             gb("n7","n6",["ent"],("folio","count","n_unsafe_older"))),
 "nested_aggregation": P(scan("n1","ii_vlh1"), scan("n2","ii_portad"), join("n3","n1","n2"),
             gb("n4","n3",["folio","ent"],("secuencia","count","n_incidents")),
             gb("n5","n4",["ent"],("n_incidents","mean","avg_incidents_per_household")),
             sort("n6","n5","avg_incidents_per_household"), limit("n7","n6",5)),
 "multi_join": P(scan("n1","ii_vlh1"), scan("n2","ii_vlh"), join("n3","n1","n2"), scan("n4","ii_portad"),
             join("n5","n3","n4"), flt("n6","n5",("vlh21","=",1),("vlh24a","=",1),("vlh08a","=",1)),
             gb("n7","n6",["ent"],("secuencia","count","n_dwelling_money_robberies"))),
 "join_fanout": P(scan("n1","ii_vlh1"), gb("n2","n1",["folio"],("secuencia","count","n_incidents")),
             scan("n3","ii_ah"), join("n4","n3","n2"), gb("n5","n4",[],("ah04a_2","mean","avg_house_value"),("n_incidents","sum","total_incidents"))),
 "anti_join + != + limit": P(scan("n1","ii_vlh"), flt("n2","n1",("vlh06","!=",1)), scan("n3","ii_vlh1"),
             ex("n4","anti_join","n2","n3","folio","folio"), sel("n5","n4",["folio","vlh04"]), limit("n6","n5",10)),
 "semi_join (old query_000001, fixed)": P(scan("n1","ii_vlh"), scan("n2","ii_portad"), join("n3","n1","n2"),
             flt("n4","n3",("vlh08a","=",1)), gb("n5","n4",["ent"],("folio","count","n_robbery_known")),
             flt("n6","n5",("n_robbery_known",">=",5)), ex("n7","semi_join","n3","n6","ent","ent"),
             gb("n8","n7",["ent"],("vlh18a","mean","avg_times_robbed")), sort("n9","n8","avg_times_robbed"), limit("n10","n9",5)),
}
