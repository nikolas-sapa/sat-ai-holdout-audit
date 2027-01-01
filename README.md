# SAT Competition 2026 AI-track holdout audit

Independent artifact audit of historical-family exposure in the SAT Competition 2026 Main-track AI result.

Paper: paper/note.pdf (LaTeX source in paper/note.tex).
Honest score: 8.0/10. See SCORECARD.md. Not a 10/10 paper.

## Correction (2027-01-01)

The revised manuscript and PDF implement the C1–C6 corrections tracked in [issue #1](https://github.com/nikolas-sapa/sat-ai-holdout-audit/issues/1). Five of six difference-in-differences intervals include zero; the interval for zhenwei_kissat-sup excludes zero. The revised language corrects the numerical range and six-baseline comparison, clarifies skipped-family manifests and the exact-name search scope, flags the unresolved organizer-slide discrepancy, and distinguishes the blog's stated historical-family share from the official split. It also removes a duplicate table inclusion and clarifies that 12 new solves were routed through the GF(3) specialist and one through subgraph-isomorphism; no claim is made about unprofiled fallback outcomes. The original published data and scripts remain unchanged. No rule violation or instance memorization is alleged.

## Headline numbers

- Scored set: 400 instances. Official split: 233 new 2026 submissions, 167 historical GBD pool.
- Strict GBD tag split: 147 prior use (36.75%), 20 main-only (5.00%), 233 new (58.25%).
- Released LymphoSAT bundle: 126 family specialist slots, 64 skipped families, 190 families and 31,829 local instances, created 2026-05-11.
- Specialist coverage: 88 of 400 scored instances (22.0%). All 88 are non-new. 0 of 233 new instances have a same-family specialist.
- Unverified LymphoSAT on prior use: rank 1 of 33, PAR-2 2894.1, 110 solved.
- Unverified LymphoSAT on new 2026: rank 10 of 33, PAR-2 4889.4, 131 solved.
- Dynamic replay on 377 CNFs: 74 of 75 profiled prior-use slot instances match their own family matcher. 14 new instances match a different family specialist (12 linear-equations to gf3-sat, 2 exam-scheduling to subgraph-isomorphism).
- Two scored instances named verbatim in specialist development notes: xor_op_n40_d3 and GreenTao_2-3-5_528.

## Claim boundaries

- No rule violation is alleged. The AI subtracks allowed family-specific training and the construction was disclosed.
- No memorization proof. The evidence is family-level exposure plus two exact named instances.
- Rank shift is exact on the fixed 400 but not statistically decisive: new-set rank bootstrap 95% CI is [1,25] over 21 family clusters.
- Only 377 of 400 CNFs were replayed dynamically. The 23 excluded files are compressed CNFs over 20 MB. Static coverage covers all 400.

## Reproduce

    ./code/run.sh

First run calls code/fetch.sh, which downloads scores.csv, the GBD main_2026 page, and green.tar.xz, extracts the bundle, and writes data/SHA256SUMS. The script then regenerates results/results.json, results/tables.tex, results/appendix.tex, and results/dynamic_summary.json. Requires Python 3 with numpy.

Pinned input hashes:

    c00d4137bc602b0cc431e52cca02e989ef4abf4c6197cd70b42abedf6c7a4d4e  scores.csv
    fd35d08a982d9850c051e83e1997f2165ccb2bcce37a7ce5ff0db271f411667b  gbd.html
    7bc2ad3278197261cee221fd8c2dd583069821213f31d63e6873495000713c70  green.tar.xz

## Layout

- paper/note.tex, paper/note.pdf: the note.
- code/load.py: parsers for scores, GBD track table, bundle.
- code/analysis.py: exact tables and 20,000-resample family-cluster bootstrap.
- code/make_tables.py, code/make_appendix.py: LaTeX tables from results.json.
- code/dynamic_summary.py: dynamic dispatcher table from results/dynamic_matches.json.
- code/profile_all.py: optional full replay of the shipped dispatcher matchers on CNFs.
- code/fetch.sh, code/run.sh: data fetch and one-command reproduction.
- results/results.json: every static number.
- results/solver_table.csv: all 33 entries on all subsets.
- results/instances.csv: per-instance class, family, coverage, dynamic match, LymphoSAT score.
- results/dynamic_matches.json: per-instance matcher replay records for 377 CNFs.
- results/named_instances.json: the two exact named instances.

## Dynamic replay method

The released dispatcher is x86-64 Linux. We copied core/, order.json, CMakeLists.txt, and the 126 shipped matchers/<family>/match.cpp files, then built the dispatcher with Clang C++20 on arm64 macOS without modifying any source. For each CNF under 20 MB compressed we ran --profile-only and then --check-match for all 126 matcher names. At most one matcher accepted any profiled formula. Match acceptance means first attempt; nested specialist binaries were not run and official scores supply the outcomes.

## Citation

If you use this audit, cite the paper and the primary sources it audits: Green 2026 LymphoSAT system description, Iser-Heule-Fazekas 2026 benchmark compilation, and the SAT Competition 2026 results. See paper/note.tex bibliography.
