import json
r=json.load(open('results.json'))
st=r['solver_table']; cov=r['coverage']; boot=r['bootstrap']; diff=r['lympho_vs_baselines']
short=lambda s: s.split('[')[0].replace('_','\\_')
out=[]
# Table 1 composition
def row1(label,key):
    c=cov[key]
    return f"{label} & {c['instances']} & {100*c['instances']/400:.2f} & {c['families']} & {c['covered_instances']} & {c['covered_families']} \\\\"
out.append(r"""\begin{table}[h]
\centering
\small
\begin{tabular}{lrrrrr}
\toprule
Class & Inst. & Share\,\% & Fam. & Spec.-cov.\ inst. & Spec.-cov.\ fam. \\
\midrule
""")
out.append(row1('Prior use','prior'))
out.append(row1('Main-only','only26'))
out.append(row1('New 2026','new'))
out.append(r"""\midrule
Total & 400 & 100.00 & 116 & 88 & 56 \\
\bottomrule
\end{tabular}
\caption{Composition of the 400 scored instances by GBD track history, and coverage by a LymphoSAT specialist slot. Prior use: the track token set contains a token other than \texttt{main\_2026} or \texttt{submissions\_2026}. Main-only: the set is exactly \{\texttt{main\_2026}\}. New: the set is \{\texttt{main\_2026}, \texttt{submissions\_2026}\}. Families overlap between classes, so family columns do not sum.}
\label{tab:composition}
\end{table}
""")
# Table 3 top-10 on prior and new
def top(k,n=10):
    rows=sorted(st.items(),key=lambda kv: kv[1][k]['par2'])[:n]
    return rows
p=top('prior'); nw=top('new')
out.append(r"""\begin{table}[h]
\centering
\footnotesize
\begin{tabular}{rlr|rlr}
\toprule
\multicolumn{3}{c|}{Prior use ($n=147$)} & \multicolumn{3}{c}{New 2026 ($n=233$)} \\
Rank & Solver & PAR-2 & Rank & Solver & PAR-2 \\
\midrule
""")
for i in range(10):
    s1,v1=p[i]; s2,v2=nw[i]
    def fmt(s): return short(s)
    out.append(f"{i+1} & {fmt(s1)} & {v1['prior']['par2']:.1f} & {i+1} & {fmt(s2)} & {v2['new']['par2']:.1f} \\\\\n")
out.append(r"""\bottomrule
\end{tabular}
\caption{Top ten of all 33 entries on the prior-use and new-2026 subsets. LymphoSAT is first on prior-use and tenth on new. Full table in Appendix.}
\label{tab:top10}
\end{table}
""")
# Table 5 bootstrap
out.append(r"""\begin{table}[h]
\centering
\small
\begin{tabular}{lrrrr}
\toprule
Subset & Rank (point) & Bootstrap median & 95\% CI & $P(\text{rank}=1)$ \\
\midrule
""")
for label,k in [('Prior use','prior'),('New 2026','new'),('All','all')]:
    bs=boot[k]['rank_all']['green_lymphosat[main-ai]']; pt=st['green_lymphosat[main-ai]'][k]['rank_all']
    out.append(f"{label} & {pt} & {bs['median']:.0f} & [{bs['lo']},{bs['hi']}] & {bs['p_rank1']:.3f} \\\\\n")
out.append(r"""\bottomrule
\end{tabular}
\caption{Family-cluster bootstrap (20{,}000 resamples) for LymphoSAT's rank among all 33 entries. The new-set rank is uncertain because only 21 families contribute new instances.}
\label{tab:boot}
\end{table}
""")
# Table 6 DiD
out.append(r"""\begin{table}[h]
\centering
\footnotesize
\begin{tabular}{lrrrr}
\toprule
Baseline & Prior diff. & New diff. & Difference & 95\% CI \\
\midrule
""")
for bname,v in diff.items():
    out.append(f"{short(bname)} & {v['old_mean_diff']:.0f} & {v['new_mean_diff']:.0f} & {v['diff_in_diff']:.0f} & [{v['did_ci'][0]:.0f},{v['did_ci'][1]:.0f}] \\\\\n")
out.append(r"""\bottomrule
\end{tabular}
\caption{Per-instance score difference (LymphoSAT minus baseline; negative is better for LymphoSAT), cluster bootstrap by family. Every difference-in-differences interval includes zero.}
\label{tab:did}
\end{table}
""")
open('tables.tex','w').write('\n'.join(out))
print('wrote tables.tex',len('\n'.join(out)))
