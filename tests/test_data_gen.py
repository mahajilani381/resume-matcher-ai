
"""Automated tests for synthetic dataset generation."""

from datetime import datetime

from src.matcher.data_gen import generate_dataset


def test_deterministic_reproducibility(tmp_path):
    first_run = tmp_path / "run1"
    second_run = tmp_path / "run2"

    generate_dataset(seed=42, output_dir=first_run)
    generate_dataset(seed=42, output_dir=second_run)

    filenames = [
        "candidates.jsonl",
        "jobs.jsonl",
        "outcomes.jsonl"
    ]

    for filename in filenames:
        assert (
            (first_run / filename).read_bytes()
            == (second_run / filename).read_bytes()
        )


def test_dataset_counts(tmp_path):
    datasets = generate_dataset(
        seed=42, output_dir=tmp_path
    )

    assert len(datasets["candidates.jsonl"]) == 300
    assert len(datasets["jobs.jsonl"]) == 60
    assert len(datasets["outcomes.jsonl"]) == 1200


def test_valid_references(tmp_path):
    datasets = generate_dataset(
        seed=42, output_dir=tmp_path
    )

    candidate_ids = {
        c["candidate_id"]
        for c in datasets["candidates.jsonl"]
    }

    job_ids = {
        j["job_id"]
        for j in datasets["jobs.jsonl"]
    }

    assert len(candidate_ids) == 300
    assert len(job_ids) == 60

    pairs = set()

    for outcome in datasets["outcomes.jsonl"]:
        assert outcome["candidate_id"] in candidate_ids
        assert outcome["job_id"] in job_ids

        pair = (
            outcome["candidate_id"],
            outcome["job_id"]
        )

        assert pair not in pairs
        pairs.add(pair)


def test_shortlisted_values(tmp_path):
    datasets = generate_dataset(
        seed=42, output_dir=tmp_path
    )

    for outcome in datasets["outcomes.jsonl"]:
        assert type(outcome["shortlisted"]) is int
        assert outcome["shortlisted"] in (0, 1)


def test_valid_timestamps(tmp_path):
    datasets = generate_dataset(
        seed=42, output_dir=tmp_path
    )

    start = datetime.fromisoformat(
        "2026-01-01T00:00:00+00:00"
    )

    end = datetime.fromisoformat(
        "2026-06-30T23:59:59+00:00"
    )

    jobs = {
        job["job_id"]: datetime.fromisoformat(
            job["created_at"]
        )
        for job in datasets["jobs.jsonl"]
    }

    for created in jobs.values():
        assert start <= created <= end

    for outcome in datasets["outcomes.jsonl"]:
        applied = datetime.fromisoformat(
            outcome["applied_at"]
        )

        assert start <= applied <= end
        assert applied >= jobs[outcome["job_id"]]
