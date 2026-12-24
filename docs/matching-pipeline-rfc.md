# Engineering RFC: Smart Resume-to-Job Matching Assistant

**Author:** Maha Jilani  
**Milestone:** Week 1 – Task 2  
**Status:** Proposed Design

## 1. Two-Stage Matching Architecture

### Objective

Design a scalable, explainable and fair matching system supporting 50,000 candidates and 5,000 active jobs without paid APIs.

### Stage 1: Candidate Job Retrieval

Normalize resume skills and use an inverted index with optional vector similarity to retrieve the top 100 relevant jobs. Precompute job representations and refresh the index when postings change.

**Target p95 latency:** <25 ms.

### Stage 2: Explainable Re-ranking

Score the retrieved jobs using weighted components:

| Scoring Component | Points |
|---|---:|
| Required skill coverage | 60 |
| Preferred skill coverage | 20 |
| Relevant experience | 10 |
| Semantic similarity | 10 |
| Total | 100 |

Each component is normalized between 0 and 1 before weighting. Prioritize jobs with complete mandatory skill coverage. Break ranking ties using job ID for deterministic results.

**Target p95 latency:** <115 ms, reserving 10 ms for API overhead.

**End-to-end p95 target:** <150 ms.

**Pipeline:** Resume → Skill Normalization → Top-100 Retrieval → Re-ranking → Explainable JSON Response.

## 2. Canonical Skill Taxonomy

| Raw Skill Aliases | Canonical Skill |
|---|---|
| Python, PYTHON | python |
| NodeJS, Node.js, Node JS | node.js |
| Vue3, VueJS, Vue.js | vue |
| sklearn, scikit-learn | scikit-learn |
| Postgres, PostgreSQL | postgresql |
| CPP, C++ | c++ |
| JS, JavaScript | javascript |
| ReactJS, React.js | react |
| Fast API, FastAPI | fastapi |
| ML, Machine Learning | machine learning |
| TS, TypeScript | typescript |
| MATLAB, Matlab | matlab |

Normalization uses lowercase conversion, whitespace removal, version-controlled alias mapping and deduplication. Preserve meaningful symbols and flag unknown skills for review.

Mandatory skills represent essential requirements; preferred skills represent additional qualifications.

Skill coverage = matched skills / total skills in the respective category.

Empty categories have their weights redistributed proportionally among applicable components. Missing mandatory skills are explicitly reported with upskilling recommendations.

## 3. Explainable API Contract

**Week 3 endpoint:** POST /api/v1/match

Accepts a candidate ID and returns ranked recommendations.

```json
{
  "candidate_id": "C0001",
  "model_version": "matcher-v1.0",
  "matching_mode": "hybrid",
  "recommendations": [
    {
      "job_id": "J001",
      "job_title": "Junior Python Developer",
      "score": 78,
      "matched_required": ["python", "sql", "git"],
      "missing_required": ["fastapi"],
      "matched_preferred": ["docker"],
      "score_breakdown": {
        "required_skills": 45,
        "preferred_skills": 20,
        "experience": 5,
        "semantic_similarity": 8
      },
      "upskilling_tip": "Learn FastAPI and build a REST API."
    }
  ]
}
```

Scores must remain between 0 and 100, with breakdown values summing to the final score. All skills use canonical names.

Invalid requests return HTTP 422; unknown candidates return HTTP 404. No suitable matches return an empty recommendations array.

Scores indicate compatibility, not hiring probability. Final recruitment decisions remain under human supervision.

## 4. Anti-Leakage, Fairness and Failure Handling

### Chronological Data Split

| Dataset | Period | Purpose |
|---|---|---|
| Training | January–April | Model training |
| Validation | May | Model tuning |
| Testing | June | Final evaluation |

Chronological splitting prevents future outcomes from influencing past predictions. Fit preprocessing and models using training data only. Use only features available at application time and exclude future shortlisting outcomes from input features.

### Fairness Policy

Exclude gender, age, date of birth, city-based stereotypes, university names, institutional prestige, candidate names and photographs from scoring and embedding inputs.

Use relevant skills, experience and sanitized technical content. Do not automatically reject fresh graduates for limited experience.

Audit historical labels for bias and test equivalent synthetic profiles with different demographic attributes for identical scores.

### Deterministic Fallback

If embeddings fail or exceed their latency budget, retrieve jobs using the inverted skill index and redistribute semantic similarity weight proportionally across remaining applicable components.

Return matching_mode as "skill_only" with the fallback model version. Preserve score explanations and upskilling tips. Log failures without exposing personal information.

### Acceptance Criteria

- Stage 1 p95 latency <25 ms.
- Stage 2 p95 latency <115 ms.
- End-to-end p95 latency <150 ms.
- Recall@100 target of at least 95%.
- NDCG@10 for ranking quality.
- Valid and explainable scores between 0 and 100.
- Deterministic results for equivalent normalized profiles.
- Successful fallback during simulated embedding failures.

Benchmark on CPU using 50,000 synthetic candidates and 5,000 active jobs. All performance targets require implementation and verification.
