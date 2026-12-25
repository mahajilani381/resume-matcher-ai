# Hybrid Resume–Job Matching: Implementation and Benchmark Report

**Project:** Resume Matcher AI  
**Author:** Maha Jilani  
**Milestone:** Week 3 – Task 1  
**Model Version:** hybrid-v1.0.0  
**Benchmark Version:** golden_eval_v1

## 1. Objective

The objective of this milestone is to implement an explainable hybrid resume–job ranking engine that combines normalized keyword matching, TF-IDF text similarity and experience alignment.

The hybrid approach addresses limitations of pure keyword matching by assigning greater importance to mandatory skills and incorporating additional textual and experience-related evidence.

## 2. Hybrid Matching Architecture

The ranking engine uses four configurable scoring components.

| Component | Weight |
|---|---:|
| Mandatory skill coverage | 55% |
| Preferred skill coverage | 20% |
| TF-IDF cosine similarity | 15% |
| Experience alignment | 10% |
| Total | 100% |

The final raw score is calculated as the weighted sum of the four normalized components, scaled to a range of 0–100.

All scoring weights, guardrail thresholds and TF-IDF settings are stored externally in `config/ranking_weights.json`.

The implementation reuses the existing Week 2 skill taxonomy and normalization engine.

## 3. Mandatory Skill Guardrail

When mandatory skill coverage falls below 50%, the final score is capped at 55.

The guardrail never increases an existing score. A candidate with a raw score below 55 retains the original score.

The response distinguishes between guardrail activation and an actual score reduction.

A deterministic unit test verifies that a candidate with 40% mandatory coverage and a raw score of 67 receives a final score of 55.

## 4. Explainable Score Attribution

The hybrid matcher returns:

- Final match score.
- Matched mandatory skills.
- Missing mandatory skills.
- Matched preferred skills.
- Individual component scores.
- Component weights.
- Weighted score contributions.
- Raw score before guardrail adjustment.
- Guardrail activation and application status.
- Guardrail score adjustment.
- Model version.

This structure makes ranking decisions traceable and supports future candidate-facing explanations.

## 5. Keyword Baseline

The baseline calculates the proportion of requested canonical skills found in a candidate's resume.

Mandatory and preferred skills receive equal importance.

The baseline does not incorporate experience alignment, TF-IDF similarity or mandatory skill guardrails.

Both models use the same skill normalization engine to maintain a consistent comparison.

## 6. Golden Evaluation Dataset

The evaluation dataset was generated deterministically using random seed 42, following the Week 2 Golden Evaluation specification.

| Dataset characteristic | Count |
|---|---:|
| Candidate–job pairs | 120 |
| Unique jobs | 12 |
| Candidates per job | 10 |
| Role families | 4 |
| Fresh graduates | 48 |
| Experienced candidates | 72 |
| Short resumes | 36 |
| Long resumes | 84 |
| Hard negatives | 30 |
| Seniority-gap cases | 16 |

The four role families are AI/ML, Backend, Frontend and Data.

Relevance labels were assigned using predefined synthetic scenarios rather than model predictions.

| Relevance label | Count |
|---|---:|
| 0 – Irrelevant | 30 |
| 1 – Weak match | 28 |
| 2 – Good match | 30 |
| 3 – Strong match | 32 |

The dataset is classified as a provisional synthetic benchmark because independent human label validation remains outstanding.

## 7. Dataset Integrity and Leakage Prevention

The evaluation dataset was checked against the existing Week 1 synthetic dataset containing 300 candidates and 60 jobs.

The validation produced the following results:

- Candidate ID overlap: 0.
- Job ID overlap: 0.
- Exact normalized resume text overlap: 0.

The dataset was frozen using a SHA-256 checksum before benchmark execution.

**SHA-256:**

`01d14e189cdace7233e1dad58117b81fa68fb3e986246716654ccab429dd0fba`

The benchmark script verifies this checksum before evaluating either model.

These checks establish identifier and exact-text separation but do not guarantee semantic independence.

## 8. Evaluation Methodology

Both ranking models were evaluated on the same frozen candidate pools.

Candidates were ranked separately for each job using descending match scores. Equal scores were resolved deterministically using ascending candidate IDs.

Relevance labels of 2 and 3 were considered relevant for binary ranking metrics.

NDCG used graded relevance with exponential gain.

Final metrics were calculated using macro averages across the 12 jobs.

## 9. Actual Benchmark Results

| Metric | Keyword Baseline | Hybrid Matcher | Delta |
|---|---:|---:|---:|
| Precision@5 | 0.9667 | 0.9667 | 0.0000 |
| NDCG@10 | 0.9683 | 0.9954 | +0.0271 |
| Recall@10 | 1.0000 | 1.0000 | 0.0000 |
| MRR | 1.0000 | 1.0000 | 0.0000 |
| Hard Negative Rate@10 | 0.2500 | 0.2500 | 0.0000 |
| Hard Negative Rate@5 | 0.0333 | 0.0167 | -0.0167 |

The hybrid matcher improved NDCG@10 by 2.71 percentage points while maintaining Precision@5 at 96.67%.

Hard Negative Rate@5 decreased from 3.33% to 1.67%, representing approximately a 50% relative reduction.

The results indicate improved graded ranking quality on the synthetic evaluation dataset.

## 10. Automated Testing

The complete project test suite produced:

- Previous tests: 40.
- New ranking tests: 35.
- Total passing tests: 75.
- Failed tests: 0.
- Execution time: 5.39 seconds.

The tests cover configuration validation, mandatory skill guardrails, exact threshold behavior, component bounds, experience alignment, alias normalization, deterministic scoring and score attribution consistency.

## 11. Reproducibility

Run the dataset separation checks:

```bash
python scripts/validate_golden_evaluation.py
```

Run the automated test suite:

```bash
python -m pytest -v
```

Run the offline benchmark:

```bash
python scripts/benchmark_matching.py
```

Detailed overall, per-job and per-role-family results are saved in:

`data/evaluation/benchmark_results_v1.json`

The frozen dataset must not be regenerated or modified to improve reported evaluation results.

## 12. Limitations and Future Improvements

The benchmark uses synthetic, templated resumes and scenario-based relevance labels. Independent human review is required before treating the benchmark as fully validated.

Because each job has only ten candidates, Recall@10 and Hard Negative Rate@10 cannot distinguish ranking performance between models.

TF-IDF measures lexical similarity rather than deep semantic relationships. Pair-local TF-IDF also uses a different fitted vocabulary for each candidate–job pair.

The benchmark's scenario construction may favor skill-based ranking, and the observed improvements should not be interpreted as evidence of production-level performance.

Future work should include independently reviewed labels, larger candidate pools, more diverse resume structures, realistic hard negatives, latency measurements and optional embedding-based similarity evaluated on a separate untouched benchmark.

## 13. Conclusion

The hybrid matching engine successfully combines configurable scoring, normalized skill coverage, lexical text similarity, experience alignment and explainable guardrails.

The offline evaluation demonstrates improved NDCG@10 and reduced hard-negative appearances within the top five results while maintaining baseline precision.

All 75 automated tests passed, providing evidence of functional correctness and compatibility with the existing project.

The implementation establishes a reproducible foundation for subsequent API integration and ranking improvements.