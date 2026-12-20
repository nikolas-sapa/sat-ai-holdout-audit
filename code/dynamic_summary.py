"""Recompute the dynamic dispatcher table from results/dynamic_matches.json."""
import os, sys, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load_gbd, load_bundle, load_scores
gbd=load_gbd(); b=load_bundle(); sc=load_scores()
meta={d['hash']:d for d in gbd}; ent={e['family'] for e in b['entries']}
dm=json.load(open('dynamic_matches.json')); prof={p['hash']:p for p in dm}
rows=[]
for cls in ['old','only26','new']:
    for cov in [True,False]:
        ids=[d['hash'] for d in gbd if d['cls']==cls and ((d['family'] in ent)==cov)]
        pr=[h for h in ids if h in prof]
        same=sum(1 for h in pr if prof[h]['n_matches'] and prof[h]['first_match']==meta[h]['family'])
        cross=sum(1 for h in pr if prof[h]['n_matches'] and prof[h]['first_match']!=meta[h]['family'])
        none=sum(1 for h in pr if not prof[h]['n_matches'])
        rows.append(dict(cls=cls,cov=cov,total=len(ids),profiled=len(pr),same=same,cross=cross,none=none,unprofiled=len(ids)-len(pr)))
tot={k:sum(r[k] for r in rows) for k in ['total','profiled','same','cross','none','unprofiled']}
by=collections.defaultdict(dict)
for r in sc: by[r['solverid']][r['instanceid']]=r
def stat(s,ids):
    rs=[by[s][i] for i in ids]
    return round(sum(r['score'] for r in rs)/len(rs),1), sum(1 for r in rs if r['status'] in ('sat-verified','unsat-verified','unsat'))
nm=[h for h,p in prof.items() if meta[h]['cls']=='new' and p['n_matches']>0]
un=[h for h,p in prof.items() if meta[h]['cls']=='new' and p['n_matches']==0]
perf={'new_matched':{'n':len(nm),'lympho':stat('green_lymphosat[main-ai]',nm),'kissat_sup':stat('zhenwei_kissat-sup[exp]',nm)},
      'new_unmatched':{'n':len(un),'lympho':stat('green_lymphosat[main-ai]',un),'kissat_sup':stat('zhenwei_kissat-sup[exp]',un)}}
out=dict(rows=rows,totals=tot,perf=perf)
json.dump(out,open('dynamic_summary.json','w'),indent=1)
print(json.dumps(out,indent=1))
