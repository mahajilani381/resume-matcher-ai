
"""Compare keyword and hybrid ranking on the frozen benchmark."""

import hashlib
import json
import math
import sys

from collections import defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "src"))

from matcher.ranking.baseline import keyword_match_score
from matcher.ranking.hybrid_matcher import hybrid_match, load_config


DATASET = ROOT / "data/evaluation/golden_eval_v1.jsonl"
CHECKSUM = ROOT / "data/evaluation/golden_eval_v1.sha256"
RESULTS = ROOT / "data/evaluation/benchmark_results_v1.json"

RELEVANCE_THRESHOLD = 2


def verify_checksum():
    """Verify that the frozen evaluation dataset is unchanged."""

    expected = CHECKSUM.read_text(
        encoding="utf-8"
    ).split()[0]

    actual = hashlib.sha256(
        DATASET.read_bytes()
    ).hexdigest()

    if actual != expected:
        raise RuntimeError(
            "Golden benchmark checksum mismatch."
        )

    return actual


def load_dataset():
    """Load frozen evaluation records."""

    with DATASET.open("r", encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def precision_at_k(labels, k):
    """Calculate binary relevance precision at k."""

    relevant = sum(
        label >= RELEVANCE_THRESHOLD
        for label in labels[:k]
    )

    return relevant / k


def recall_at_k(labels, k):
    """Calculate binary relevance recall at k."""

    total_relevant = sum(
        label >= RELEVANCE_THRESHOLD
        for label in labels
    )

    if total_relevant == 0:
        return 0.0

    retrieved_relevant = sum(
        label >= RELEVANCE_THRESHOLD
        for label in labels[:k]
    )

    return retrieved_relevant / total_relevant


def dcg_at_k(labels, k):
    """Calculate discounted cumulative gain."""

    return sum(
        (2 ** label - 1) / math.log2(index + 2)
        for index, label in enumerate(labels[:k])
    )


def ndcg_at_k(labels, k):
    """Calculate normalized discounted cumulative gain."""

    actual = dcg_at_k(labels, k)

    ideal = dcg_at_k(
        sorted(labels, reverse=True), k
    )

    if ideal == 0:
        return 0.0

    return actual / ideal


def reciprocal_rank(labels):
    """Return reciprocal rank of the first relevant result."""

    for rank, label in enumerate(labels, start=1):
        if label >= RELEVANCE_THRESHOLD:
            return 1.0 / rank

    return 0.0


def hard_negative_rate_at_k(ranked_records, k):
    """Calculate the proportion of hard negatives in top k."""

    return sum(
        row["hard_negative"]
        for row in ranked_records[:k]
    ) / k


def baseline_score(row):
    """Score a candidate using pure keyword overlap."""

    return keyword_match_score(
        row["resume_text"],
        row["required_skills"],
        row["preferred_skills"],
    )


def hybrid_score(row):
    """Score a candidate using the hybrid matcher."""

    result = hybrid_match(
        resume_text=row["resume_text"],
        job_description=row["job_description"],
        required_skills=row["required_skills"],
        preferred_skills=row["preferred_skills"],
        candidate_years=row["candidate_years"],
        required_years=row["required_years"],
    )

    return result["score"]


def evaluate_job(records, scoring_function):
    """Rank one job's candidates and calculate metrics."""

    scored = [
        (scoring_function(row), row)
        for row in records
    ]

    # Stable tie-breaking independent of relevance labels.
    scored.sort(
        key=lambda item: (
            -item[0],
            item[1]["candidate_id"],
        )
    )

    ranked = [
        row for score, row in scored
    ]

    labels = [
        row["relevance_label"]
        for row in ranked
    ]

    return {
        "precision_at_5": precision_at_k(labels, 5),
        "ndcg_at_10": ndcg_at_k(labels, 10),
        "recall_at_10": recall_at_k(labels, 10),
        "mrr": reciprocal_rank(labels),
        "hard_negative_rate_at_10":
            hard_negative_rate_at_k(ranked, 10),
        "hard_negative_rate_at_5":
            hard_negative_rate_at_k(ranked, 5),
    }


def aggregate_metrics(results):
    """Calculate macro averages across jobs."""

    metric_names = results[0].keys()

    return {
        metric: mean(
            result[metric] for result in results
        )
        for metric in metric_names
    }


def evaluate_model(grouped_jobs, scoring_function):
    """Evaluate a ranking model across all benchmark jobs."""

    per_job = {}
    per_family = defaultdict(list)

    for job_id, records in sorted(grouped_jobs.items()):
        metrics = evaluate_job(
            records, scoring_function
        )

        per_job[job_id] = metrics

        family = records[0]["role_family"]
        per_family[family].append(metrics)

    return {
        "overall": aggregate_metrics(
            list(per_job.values())
        ),
        "per_job": per_job,
        "per_family": {
            family: aggregate_metrics(results)
            for family, results in sorted(
                per_family.items()
            )
        },
    }


def print_comparison(baseline, hybrid):
    """Print actual benchmark comparison results."""

    names = {
        "precision_at_5": "Precision@5",
        "ndcg_at_10": "NDCG@10",
        "recall_at_10": "Recall@10",
        "mrr": "MRR",
        "hard_negative_rate_at_10": "Hard Negative Rate@10",
        "hard_negative_rate_at_5": "Hard Negative Rate@5",
    }

    print()
    print("OFFLINE BENCHMARK COMPARISON")
    print("-" * 70)

    print(
        f"{'Metric':<25}"
        f"{'Keyword':>12}"
        f"{'Hybrid':>12}"
        f"{'Delta':>12}"
    )

    print("-" * 70)

    for key, name in names.items():
        baseline_value = baseline[key]
        hybrid_value = hybrid[key]
        delta = hybrid_value - baseline_value

        print(
            f"{name:<25}"
            f"{baseline_value:>12.4f}"
            f"{hybrid_value:>12.4f}"
            f"{delta:>+12.4f}"
        )

    print("-" * 70)


def main():
    checksum = verify_checksum()
    records = load_dataset()

    grouped_jobs = defaultdict(list)

    for row in records:
        grouped_jobs[row["job_id"]].append(row)

    assert len(records) == 120
    assert len(grouped_jobs) == 12

    assert all(
        len(rows) == 10
        for rows in grouped_jobs.values()
    )

    print("Benchmark checksum verified.")
    print("Evaluation pairs:", len(records))
    print("Unique jobs:", len(grouped_jobs))
    print("Candidates per job: 10")
    print("Model version:", load_config()["model_version"])

    baseline = evaluate_model(
        grouped_jobs, baseline_score
    )

    hybrid = evaluate_model(
        grouped_jobs, hybrid_score
    )

    print_comparison(
        baseline["overall"],
        hybrid["overall"],
    )

    results = {
        "benchmark_version": "golden_eval_v1",
        "benchmark_sha256": checksum,
        "benchmark_status": "provisional_synthetic",
        "model_version": load_config()["model_version"],
        "ranking_configuration": load_config(),
        "evaluation_pairs": len(records),
        "unique_jobs": len(grouped_jobs),
        "relevance_threshold": RELEVANCE_THRESHOLD,
        "aggregation": "macro_average_per_job",
        "tie_breaker": "candidate_id_ascending",
        "keyword_baseline": baseline,
        "hybrid_matcher": hybrid,
        "delta": {
            metric: (
                hybrid["overall"][metric]
                - baseline["overall"][metric]
            )
            for metric in baseline["overall"]
        },
        "limitations": [
            "Synthetic scenario-based relevance labels.",
            "Independent human label review is outstanding.",
            "Only ten candidates per job.",
            "Recall@10 and hard-negative rate@10 "
            "cannot distinguish ranking quality in this pool.",
            "TF-IDF measures lexical similarity.",
            "Templated resumes may favor skill-based ranking.",
        ],
    }

    RESULTS.write_text(
        json.dumps(results, indent=2) + "\n",
        encoding="utf-8",
    )

    print()
    print("Results saved to:", RESULTS)
    print("Benchmark evaluation completed.")


if __name__ == "__main__":
    main()
