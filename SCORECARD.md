# Honest scorecard: SAT Competition 2026 AI-track holdout audit

Date: 2026-12-20. Scored against outputs/ten-of-ten-gates.md.

## Verdict

**Honest score: 8.0 / 10. Not a 10/10 paper.**

This is the strongest candidate produced in this session. It is a real executed audit with an exact result, a live decision clock, a one-command artifact, and explicit non-claims. It is not a 10/10 because the core fact was already disclosed by the solver author and the organizers, and the author already recommended the fix. The paper's contribution is independent quantification and an artifact, not a discovery that changes what insiders believe. No independent validation yet, so the gates cap it at 8.5.

## Category scores

| Category | Score | Reason |
|---|---:|---|
| Novelty | 7.5 | First independent join of official scores, GBD track tags, and released bundle. But author paper states 80/20 family training; author blog states dependence on historical families; organizers report 167/233 and discuss mitigation. Wedge is measurement, not new mechanism. |
| Impact | 7.5 | Direct input to SAT Competition 2027 AI-subtrack rule. Exact numbers: 147 strict prior-use, 0/233 new instances covered, rank 1 to 10, AI-tagged leader changes on new-only. But author already recommends new-only formulas, so adoption is not caused by this paper alone. |
| Reference strength | 9.0 | Primary sources read: proceedings chapter, LymphoSAT system description, hyperspecialization paper, slides, GBD, selection script, released bundle. Clear differentiation from each. |
| Technical depth | 7.5 | Exact artifact join, family-cluster bootstrap, dynamic replay of 126 shipped matchers on 377 CNFs, two exact named instances. No new algorithm or theorem. |
| Reproducibility | 9.5 | code/run.sh fetches public inputs and regenerates tables. Dynamic match records included. Data hashes pinned. Not 10 only because the full dynamic replay needs compiling the shipped C++ core and downloading CNFs. |
| Correctness | 9.0 | Counts and ranks exact on the fixed 400. Bootstrap and DiD reported honestly with wide intervals. 23 large CNFs not profiled dynamically; static coverage covers all 400. |
| Citation potential | 7.0 | Plausible cites from SAT competition organizers, benchmark-contamination and evaluation researchers, and LLM coding-agent evaluation. Actual uptake unknown; SAT is a small community. |

Weighted overall: about 8.1, rounded down to **8.0** because Gate 2 is only partial and Gate 10 fails.

## Hard gates

| Gate | Status | Evidence |
|---|---|---|
| 0 live clock | PASS | SAT Competition 2027 annual cycle; 2026 slides put mitigation up for discussion; 2027 call not posted. |
| 1 contested claim | PASS | Does the 2026 AI-track score measure generalization beyond the training database? Organizers call it the real challenge; author says the result depends on historical-family sampling. |
| 2 decision-changing | PARTIAL | Gives the exact numbers a 2027 rule decision needs and shows the AI-tagged leader changes on new-only. But author already recommends new-only formulas, and organizers already list the mitigation. Evidence, not a new option. |
| 3 novelty | PASS, narrow | No earlier independent audit of this join found. Wedge: official scores x GBD tags x released bundle x dynamic matcher replay. |
| 4 feasibility | PASS | CPU-only laptop, public data, no credentials. |
| 5 correctness | PASS | Executed counts and ranks; 20,000-resample family bootstrap; dynamic replay of all 126 matchers; exact named-instance search. |
| 6 artifact | PASS | code/run.sh; results JSON, CSV, LaTeX tables; per-instance records; dynamic match records. |
| 7 integrity | PASS | Explicit non-claims: no rule violation, no memorization proof, rank shift not statistically decisive, verified entry reported, gf3 cross-family transfer reported. AI disclosure. |
| 8 references | PASS | Primary sources read and differentiated. |
| 9 citation surface | PASS, modest | SAT organizers and benchmark maintainers; evaluation/contamination researchers; LLM-agent and hyperspecialization researchers. |
| 10 independent validation | FAIL | No reviewer, coauthor, or external artifact user yet. Overall cap 8.5. |

## What would move it toward 10

1. Organizers or the author cite or adopt the audit in the 2027 rule decision.
2. Independent reproduction or review by a SAT organizer or benchmark researcher.
3. Extend the audit to all AI tracks and other 2026/2027 competitions to turn it from a case study into a benchmark-methods result.
4. Add the 23 large CNFs to the dynamic replay, or run the nested specialists to confirm fallback outcomes.

None of these is a writing task. They need external uptake or substantially more compute and scope.

## Negative results kept in the paper

- Family-cluster bootstrap gives new-set rank 95% CI [1,25]; the rank shift is not statistically decisive.
- Every difference-in-differences interval includes zero.
- LymphoSAT beats its main baseline on only 49.0% of prior-use instances; PAR-2 advantage comes from avoided timeouts, not majority wins.
- The proof-checking LymphoSAT entry is weak everywhere: rank 31 of 33 on all 400.
- The new-set score is partly carried by a cross-family GF(3) specialist solving 12 new linear-equations instances in zero time; this is genuine transfer and is reported.
- Only 2 of 400 instances are exact-name matched; named mentions are a lower bound, not an overlap estimate.
