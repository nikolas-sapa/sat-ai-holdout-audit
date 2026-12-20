"""Run the released LymphoSAT dispatcher profiler + all 126 matchers on scored CNFs."""
import os, sys, json, subprocess, concurrent.futures, time, threading
BASE=os.path.dirname(os.path.abspath(__file__))
BIN=os.path.join(BASE,'lympho-build','solver')
order=json.load(open(os.path.join(BASE,'lympho-build','order.json')))['solver_order']
head={h['url'].rsplit('/',1)[-1]:h for h in json.load(open(os.path.join(BASE,'head.json')))}
LIMIT=20_000_000
local=threading.local()

def run_one(hid):
    out=os.path.join(BASE,'prof',hid+'.json')
    if os.path.exists(out):
        return hid,'skip'
    xz=os.path.join(BASE,'dl',hid+'.xz')
    if not os.path.exists(xz) or os.path.getsize(xz)!=head[hid]['size'] or head[hid]['size']>LIMIT:
        return hid,'missing'
    if not hasattr(local,'tag'):
        local.tag='%d-%d'%(os.getpid(),threading.get_ident())
    cnf=os.path.join(BASE,'tmp','cnf-'+local.tag+'.cnf')
    prof=os.path.join(BASE,'tmp','prof-'+local.tag+'.json')
    try:
        with open(cnf,'wb') as f:
            r=subprocess.run(['xz','-dc',xz],stdout=f,stderr=subprocess.PIPE,timeout=900)
        if r.returncode!=0: return hid,'xz error '+r.stderr.decode()[:100]
        r=subprocess.run([BIN,cnf,'--profile-only',prof],capture_output=True,timeout=1800)
        if r.returncode!=0 or not os.path.exists(prof):
            return hid,'profiler error rc=%d %s'%(r.returncode,r.stderr.decode()[:120])
        pj=json.load(open(prof))
        matches=[]
        for name in order:
            q=subprocess.run([BIN,'--check-match',prof,name],capture_output=True,text=True,timeout=60)
            if q.stdout.strip()=='1': matches.append(name)
        keep={k:pj[k] for k in ('num_vars','num_clauses','binary_clause_fraction','all_positive_clause_fraction','all_negative_clause_fraction','normalized_clause_span_mean','clauses_per_var','avg_clause_len','dominant_clause_len','parse_error') if k in pj}
        json.dump({'hash':hid,'matches':matches,'first_match':matches[0] if matches else None,'n_matches':len(matches),'profile':keep},open(out,'w'))
        return hid,'ok n_matches=%d'%len(matches)
    except Exception as e:
        return hid,'EXC '+repr(e)[:150]

todo=[h for h in head if head[h]['size']<=LIMIT]
print('todo',len(todo),flush=True)
t0=time.time()
with concurrent.futures.ThreadPoolExecutor(4) as ex:
    for i,(hid,res) in enumerate(ex.map(run_one,todo)):
        if res.startswith(('EXC','xz error','profiler error')): print('ERR',hid,res,flush=True)
        if i%20==0: print(i,round(time.time()-t0,1),hid,res,flush=True)
print('done',round(time.time()-t0,1),flush=True)
