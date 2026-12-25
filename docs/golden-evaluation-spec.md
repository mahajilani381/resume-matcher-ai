
# Golden Evaluation Set Specification

**Project:** Smart Resume-to-Job Matching Assistant
**Author:** Maha Jilani
**Version:** 1.0
**Milestone:** Week 2 - Task 3
**Status:** Proposed Specification

## 1. Objective

The Golden Evaluation Set will provide a fixed benchmark
for comparing the hybrid resume-to-job matching system
against a basic keyword-search baseline.

Each candidate-job pair will receive a human-defined
relevance label from 0 to 3. Labels will be assigned
independently of model-generated matching scores.

The benchmark will measure ranking quality, technical
skill relevance, robustness and performance across
different candidate profiles.

## 2. Four-Tier Relevance Labeling Rubric

### Label 3 - Ideal Shortlist

- Meets all mandatory technical skill requirements.
- Meets the required experience or seniority level.
- Provides relevant project or practical work evidence.
- Has no significant mandatory skill gaps.

Example: A junior backend candidate with Python, FastAPI,
SQL, Pytest and a deployed REST API project.

### Label 2 - Strong Match

- Meets most core technical requirements.
- Has transferable skills that address minor gaps.
- Meets the required seniority level.
- Requires limited additional training.

Example: A candidate with Python, SQL and Django but
without direct FastAPI experience.

### Label 1 - Adjacent or Stretch Match

- Demonstrates relevant foundational or transferable skills.
- Has significant mandatory skill or experience gaps.
- Requires substantial training before becoming suitable.

Example: A Python data analysis candidate with Pandas
and NumPy but no backend or API development experience.

### Label 0 - Hard Negative or Mismatch

- Lacks the essential technical foundation for the role.
- May have a similar job title but an incompatible stack.
- May have a critical seniority or qualification mismatch.

Example: A Java Spring Boot developer applying for a
Python/FastAPI role without any Python experience.

### 2.1 Boundary Rules

- Assign label 3 only when all mandatory requirements
  and relevant evidence are present.
- Assign label 2 when remaining gaps are minor and
  transferable skills provide a realistic alternative.
- Assign label 1 when major gaps require substantial
  training but relevant foundations exist.
- Assign label 0 when the essential technical foundation
  is absent or a non-negotiable requirement is unmet.
- Preferred skills alone must not compensate for missing
  essential requirements.
- Do not use gender, age, city or university prestige
  when assigning relevance labels.
- Fresh graduates may demonstrate competence through
  academic, personal or open-source projects.

### 2.2 Reviewer Agreement Protocol

Two reviewers will independently label each pair using
the same rubric without viewing model predictions.

The target exact-label agreement is at least 85%.

Agreement = (Number of identical labels / Total pairs)
            x 100

Disagreements will be reviewed and resolved through
documented adjudication before freezing the benchmark.

If agreement falls below 85%, the boundary rules will
be clarified and the affected pairs will be relabeled.

## 3. Dataset Composition and Hard Negatives

The proposed Golden Evaluation Set will contain 120
synthetic candidate-job pairs across four role families.

### 3.1 Role Family Distribution

| Role Family | Label 3 | Label 2 | Label 1 | Label 0 | Total |
|-------------|---------|---------|---------|---------|-------|
| AI/ML       | 8       | 7       | 7       | 8       | 30    |
| Backend     | 8       | 7       | 7       | 8       | 30    |
| Frontend    | 8       | 8       | 7       | 7       | 30    |
| Data        | 8       | 8       | 7       | 7       | 30    |
| Total       | 32      | 30      | 28      | 30      | 120   |

All 30 label-0 pairs will be deliberately designed hard
negatives with similar job titles but incompatible core
technical stacks.

Hard-negative coverage = 30 / 120 = 25%

This exceeds the minimum requirement of 20%.

### 3.2 Hard-Negative Examples

| Role Family | Target Job | Misleading Candidate |
|-------------|------------|----------------------|
| AI/ML | Python/PyTorch ML Engineer | ML Engineer with MATLAB only and no Python or ML framework experience |
| Backend | Python/FastAPI Developer | Backend Developer with Java Spring Boot and Oracle only |
| Frontend | React/TypeScript Developer | Frontend Developer with Angular and JavaScript only, without React or TypeScript |
| Data | SQL/Python Data Analyst | Data Analyst with Excel reporting only and no SQL or Python |

Each example assumes that the missing core stack is
essential and non-substitutable for the target role.

These cases will test whether the matching system relies
on actual technical competence rather than job titles
or superficial keyword similarity.

### 3.3 Candidate Profile Distribution

The dataset will include:

- 48 fresh-graduate candidate-job pairs (40%).
- 72 experienced candidate-job pairs (60%).
- 36 short or sparse resume pairs (30%).
- 84 longer, detailed resume pairs (70%).
- At least 12 seniority-gap cases (10%).

Each role family will include 12 fresh-graduate pairs,
18 experienced pairs and 9 sparse resume pairs.

Seniority-gap cases will include candidates with relevant
technical skills but insufficient experience for roles
with explicit senior-level requirements.

Fresh graduates will not be penalized solely for lacking
employment history. Academic projects, personal projects
and open-source contributions will count as evidence
when appropriate for the role.

These profile categories may overlap and are not
additional pairs beyond the planned total of 120.

### 3.4 Dataset Record Structure

Each evaluation record will contain:

- pair_id: Unique candidate-job pair identifier.
- candidate_id: Synthetic candidate identifier.
- job_id: Synthetic job identifier.
- role_family: AI/ML, Backend, Frontend or Data.
- resume_text: Synthetic candidate resume.
- job_description: Target role requirements.
- relevance_label: Integer from 0 to 3.
- hard_negative: Boolean indicator.
- experience_group: Fresh graduate or experienced.
- resume_length_group: Short or long.
- seniority_gap: Boolean indicator.
- label_reason: Explanation supporting the relevance label.

All resumes and job descriptions will be synthetic.
No real personal or confidential candidate information
will be included in the evaluation dataset.

## 4. Evaluation Slices and Ranking Metrics

### 4.1 Evaluation Slices

The matching system will be evaluated across the
following candidate and job categories:

| Slice | Groups | Purpose |
|-------|--------|---------|
| Experience | Fresh graduate vs experienced | Detect unfair disadvantages for entry-level candidates |
| Resume length | Short vs long | Measure robustness against sparse information |
| Role family | AI/ML, Backend, Frontend, Data | Identify domain-specific weaknesses |
| Hard negatives | Hard negative vs other pairs | Detect misleading title-based matches |
| Seniority | Seniority gap vs aligned | Evaluate experience-level matching |

Short resumes will contain fewer than 150 words.
Long resumes will contain at least 150 words.

Slice membership will be assigned before evaluation.
Each slice report will include its sample count.

### 4.2 Ranking Metrics

The following metrics will compare the hybrid ranker
against the keyword-search baseline:

- NDCG@10: Measures ranking quality using graded
  relevance labels from 0 to 3.
- Precision@5: Measures the proportion of the top five
  candidates with relevance labels of 2 or 3.
- Recall@10: Measures the proportion of relevant
  candidates retrieved within the top ten results.
- MRR: Measures the reciprocal rank of the first
  relevant candidate, using labels 2 and 3.
- Hard-negative rate@10: Measures the proportion of
  top-ten results that are designated hard negatives.

Metrics will be calculated per job and macro-averaged
across jobs. Jobs with no relevant candidates will be
reported separately for relevance-dependent metrics.

Both systems will use identical candidate pools,
job descriptions, relevance labels and metric definitions.

The primary success criterion will be improved NDCG@10
without increased hard-negative retrieval or substantial
performance degradation across evaluation slices.

## 5. Benchmark Governance and Versioning

### 5.1 Frozen Evaluation Dataset

The proposed benchmark will be stored as:

data/evaluation/golden_eval_v1.jsonl

Each line will contain one candidate-job pair.

The dataset will be frozen only after:

1. All 120 records have been created.
2. Schema and distribution checks have passed.
3. Independent reviewer agreement reaches at least 85%.
4. Label disagreements have been resolved.
5. Training and validation overlap checks have passed.

After approval, the dataset will be treated as immutable.

### 5.2 SHA-256 Checksum

A SHA-256 checksum will verify the integrity of the
frozen evaluation file.

The checksum can be generated using PowerShell:

    Get-FileHash data/evaluation/golden_eval_v1.jsonl -Algorithm SHA256

The resulting hash will be recorded in:

data/evaluation/golden_eval_v1.sha256

The benchmark manifest will record:

- Dataset version.
- SHA-256 checksum.
- Number of candidate-job pairs.
- Label and role-family distributions.
- Review approval date.
- Reviewer agreement percentage.
- Git commit identifier.

Before each official evaluation, the checksum will be
recomputed and compared with the recorded value.

A checksum mismatch will invalidate the evaluation run.

Any approved dataset correction will require a new
version, checksum and documented changelog. The previous
version will remain available for reproducibility.

### 5.3 Data Leakage Prevention

The chronological split established in Week 1 will
remain unchanged:

- January to April: Training data.
- May: Validation and hyperparameter tuning.
- June: Final chronological test data.

The Golden Evaluation Set will be a separate,
independently constructed synthetic holdout benchmark.

Candidate IDs, job IDs, pair IDs and normalized text
fingerprints will be checked for overlap with training,
validation and chronological test datasets.

Golden evaluation labels must never be used for:

- Model training or feature fitting.
- Hyperparameter optimization.
- Score-weight selection.
- Threshold calibration.
- Prompt or matching-rule optimization.

All tuning decisions will use validation data only.

The final model configuration will be locked before
official golden benchmark evaluation.

If benchmark results influence further development,
the exposed benchmark will be treated as diagnostic
data and a new untouched holdout will be required.

## 6. Acceptance Criteria

The specification will be considered implemented when:

- Exactly 120 synthetic evaluation pairs are available.
- Four role families contain 30 pairs each.
- Hard-negative coverage is at least 25%.
- Fresh-graduate and sparse-resume slices are represented.
- All relevance labels are valid integers from 0 to 3.
- Independent reviewer agreement reaches at least 85%.
- Dataset overlap checks pass.
- The frozen dataset has a verified SHA-256 checksum.
- Baseline and hybrid ranking metrics are reproducible.

## 7. Conclusion

The Golden Evaluation Set will provide a consistent,
transparent and reproducible benchmark for evaluating
resume-to-job matching quality.

Graded relevance labels, hard-negative examples,
evaluation slices and strict anti-leakage controls
will support reliable comparison between the keyword
baseline and the future hybrid ranking system.

This document defines the proposed evaluation protocol.
Dataset generation, reviewer validation, checksum
creation and benchmark execution remain future work.
