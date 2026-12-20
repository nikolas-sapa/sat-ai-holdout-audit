import json
r=json.load(open('results.json')); st=r['solver_table']
short=lambda s: s.split('[')[0].replace('_','\\_')
tag=lambda s: s.split('[')[1][:-1].replace('-','\\-')
rows=sorted(st.items(),key=lambda kv: kv[1]['all']['par2'])
out=[r"""\begin{table}[p]
\centering
\scriptsize
\begin{tabular}{rlrrrrrr}
\toprule
& & \multicolumn{2}{c}{All ($n=400$)} & \multicolumn{2}{c}{Prior use ($n=147$)} & \multicolumn{2}{c}{New 2026 ($n=233$)} \\
Solver & Tag & PAR-2 & Solved & Rank & PAR-2 & Rank & PAR-2 \\
\midrule
"""]
for s,v in rows:
    out.append(f"{short(s)} & {tag(s)} & {v['all']['par2']:.1f} & {v['all']['solved']} & {v['prior']['rank_all']} & {v['prior']['par2']:.1f} & {v['new']['rank_all']} & {v['new']['par2']:.1f} \\\\\n")
out.append(r"""\bottomrule
\end{tabular}
\caption{All 33 sequential entries on the official scores. Rank is among all 33. Main-only ($n=20$) results are in the artifact.}
\label{tab:full}
\end{table}
""")
open('appendix.tex','w').write(''.join(out))
print('ok')
