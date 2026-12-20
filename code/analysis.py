"""SAT Competition 2026 AI-track holdout audit: exact tables + family-cluster bootstrap."""
import sys, os, json, collections, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from load import load_gbd, load_scores, load_bundle

B = 20000
rng = np.random.default_rng(20261220)

gbd = load_gbd(); sc = load_scores(); bundle = load_bundle()
H = [d['hash'] for d in gbd]
idx = {h: i for i, h in enumerate(H)}
fam = [d['family'] for d in gbd]
cls = [d['cls'] for d in gbd]
entries = {e['family']: e for e in bundle['entries']}
skipped = {e['family']: e for e in bundle['skipped_families']}
covered = [f in entries for f in fam]

solvers = sorted({r['solverid'] for r in sc})
S = len(solvers); N = len(H)
score = np.zeros((S, N)); solved = np.zeros((S, N), dtype=bool)
sidx = {s: i for i, s in enumerate(solvers)}
for r in sc:
    i = sidx[r['solverid']]; j = idx[r['instanceid']]
    score[i, j] = r['score']
    solved[i, j] = r['status'] in ('sat-verified', 'unsat-verified', 'unsat')
ai = [s for s in solvers if s.endswith('-ai]')]
ai_idx = [sidx[s] for s in ai]
LY = 'green_lymphosat[main-ai]'
ly = sidx[LY]

def par(i, ids): return float(score[i, ids].mean())
def rank_of(i, ids, pool=None):
    pool = range(S) if pool is None else pool
    v = score[i, ids].mean()
    return 1 + sum(1 for t in pool if t != i and score[t, ids].mean() < v - 1e-12)
def ids_of(pred): return np.array([j for j in range(N) if pred(j)], dtype=int)

subsets = {
    'all': np.arange(N),
    'prior': ids_of(lambda j: cls[j] == 'old'),
    'only26': ids_of(lambda j: cls[j] == 'only26'),
    'new': ids_of(lambda j: cls[j] == 'new'),
    'old167': ids_of(lambda j: cls[j] in ('old', 'only26')),
}
out = {'counts': {}, 'solver_table': {}, 'coverage': {}, 'bundle': {}}

for k, ids in subsets.items():
    out['counts'][k] = {'instances': int(len(ids)), 'families': len({fam[j] for j in ids})}

# ---- per-solver table ----
for s in solvers:
    i = sidx[s]
    row = {}
    for k, ids in subsets.items():
        row[k] = {'par2': round(par(i, ids), 2), 'solved': int(solved[i, ids].sum()),
                  'rank_all': rank_of(i, ids), 'rank_ai': rank_of(i, ids, ai_idx) if s in ai else None}
    out['solver_table'][s] = row

# ---- coverage table ----
cov = {}
for k in ['prior', 'only26', 'new', 'old167', 'all']:
    ids = subsets[k]
    c = [j for j in ids if covered[j]]
    cov[k] = {'instances': int(len(ids)), 'covered_instances': len(c),
              'covered_families': len({fam[j] for j in c}),
              'families': len({fam[j] for j in ids}),
              'skipped_families': len({fam[j] for j in ids if fam[j] in skipped}),
              'absent_families': len({fam[j] for j in ids if fam[j] not in entries and fam[j] not in skipped})}
out['coverage'] = cov

# ---- bundle metadata ----
out['bundle'] = {
    'created_at': bundle['created_at'], 'scenario_families': bundle['scenario']['families_total'],
    'scenario_instances': bundle['scenario']['instances_total'], 'entries': len(bundle['entries']),
    'skipped': len(bundle['skipped_families']),
    'distinct_specialist_names': len({e['solver']['name'] for e in bundle['entries']}),
    'matcher_models': dict(collections.Counter(e['matcher'].get('model') for e in bundle['entries'])),
}

# ---- family-cluster bootstrap ----
def cluster_boot(ids, nboot=B):
    fams = sorted({fam[j] for j in ids})
    clusters = [np.array([j for j in ids if fam[j] == f], dtype=int) for f in fams]
    F = len(clusters)
    res = np.empty((nboot, S))
    ranks_all = np.empty((nboot, S), dtype=np.int16)
    ranks_ai = np.empty((nboot, len(ai_idx)), dtype=np.int16)
    for b in range(nboot):
        pick = rng.integers(0, F, F)
        sel = np.concatenate([clusters[p] for p in pick])
        v = score[:, sel].mean(axis=1)
        res[b] = v
        order = np.argsort(np.argsort(v, kind='stable'), kind='stable') + 1
        ranks_all[b] = order
        va = v[ai_idx]
        ranks_ai[b] = np.argsort(np.argsort(va, kind='stable'), kind='stable') + 1
    return res, ranks_all, ranks_ai

boot = {}
for k in ['prior', 'new', 'all']:
    ids = subsets[k]
    res, ra, rai = cluster_boot(ids)
    d = {'par2_ci': {}, 'rank_all': {}, 'rank_ai': {}}
    for s in solvers:
        i = sidx[s]
        lo, hi = np.percentile(res[:, i], [2.5, 97.5])
        d['par2_ci'][s] = [round(float(lo), 1), round(float(hi), 1)]
        r = ra[:, i]
        d['rank_all'][s] = {'median': float(np.median(r)), 'lo': int(np.percentile(r, 2.5)), 'hi': int(np.percentile(r, 97.5)),
                            'p_rank1': round(float((r == 1).mean()), 4), 'p_top3': round(float((r <= 3).mean()), 4)}
        if s in ai:
            r = rai[:, ai_idx.index(i)]
            d['rank_ai'][s] = {'median': float(np.median(r)), 'lo': int(np.percentile(r, 2.5)), 'hi': int(np.percentile(r, 97.5)),
                               'p_rank1': round(float((r == 1).mean()), 4), 'p_top3': round(float((r <= 3).mean()), 4)}
    boot[k] = d
out['bootstrap'] = boot

# ---- LymphoSAT vs baselines: old-vs-new differential, cluster bootstrap ----
baselines = ['anders_satsuma-iter-ae-kissat-mab[main]', 'anders_satsuma-iter-kissat[main]',
             'zheng_kissat-mab-hypre[main]', 'zheng_kissat-mab-hypre-evolve[main-ai]',
             'zhenwei_mergesat-l[main-ai]', 'zhenwei_kissat-sup[exp]']
def diff_boot(ids_a, ids_b, base, nboot=B):
    def prep(ids):
        fams = sorted({fam[j] for j in ids})
        return [np.array([j for j in ids if fam[j] == f], dtype=int) for f in fams]
    ca, cb = prep(ids_a), prep(ids_b)
    d = score[ly] - score[sidx[base]]
    out_a = np.empty(nboot); out_b = np.empty(nboot)
    for b in range(nboot):
        sa = np.concatenate([ca[p] for p in rng.integers(0, len(ca), len(ca))])
        sb = np.concatenate([cb[p] for p in rng.integers(0, len(cb), len(cb))])
        out_a[b] = d[sa].mean(); out_b[b] = d[sb].mean()
    return out_a, out_b

diff = {}
old_ids, new_ids = subsets['prior'], subsets['new']
for base in baselines:
    d = score[ly] - score[sidx[base]]
    oa, ob = diff_boot(old_ids, new_ids, base)
    delta = oa - ob
    diff[base] = {
        'old_mean_diff': round(float(d[old_ids].mean()), 1),
        'new_mean_diff': round(float(d[new_ids].mean()), 1),
        'diff_in_diff': round(float(d[old_ids].mean() - d[new_ids].mean()), 1),
        'did_ci': [round(float(np.percentile(delta, 2.5)), 1), round(float(np.percentile(delta, 97.5)), 1)],
        'old_win_rate': round(float((d[old_ids] < 0).mean()), 3),
        'new_win_rate': round(float((d[new_ids] < 0).mean()), 3),
        'old_ci': [round(float(np.percentile(oa, 2.5)), 1), round(float(np.percentile(oa, 97.5)), 1)],
        'new_ci': [round(float(np.percentile(ob, 2.5)), 1), round(float(np.percentile(ob, 97.5)), 1)],
    }
out['lympho_vs_baselines'] = diff

json.dump(out, open('results.json', 'w'), indent=1)
print('wrote results.json')
# short stdout summary
print('counts', out['counts'])
print('coverage', json.dumps(cov))
for k in ['prior', 'new']:
    print(k, 'lympho rank_all', boot[k]['rank_all'][LY], 'rank_ai', boot[k]['rank_ai'][LY])
for s in ['zheng_kissat-mab-hypre-evolve[main-ai]', 'zhenwei_mergesat-l[main-ai]', 'anders_satsuma-iter-kissat[main]', 'zhenwei_kissat-sup[exp]']:
    print(s, 'prior', boot['prior']['rank_all'][s], 'new', boot['new']['rank_all'][s])
print('DiD', json.dumps(diff, indent=0)[:1200])
