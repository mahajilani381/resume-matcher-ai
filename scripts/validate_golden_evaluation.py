
"""Check golden evaluation integrity and dataset separation."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

GOLDEN_PATH = ROOT / "data/evaluation/golden_eval_v1.jsonl"
CANDIDATES_PATH = ROOT / "data/synthetic/candidates.jsonl"
JOBS_PATH = ROOT / "data/synthetic/jobs.jsonl"


def load_jsonl(path):
    with path.open("r", encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def normalize_text(text):
    return " ".join(text.casefold().split())


def main():
    golden = load_jsonl(GOLDEN_PATH)
    candidates = load_jsonl(CANDIDATES_PATH)
    jobs = load_jsonl(JOBS_PATH)

    golden_candidate_ids = {
        row["candidate_id"] for row in golden
    }

    existing_candidate_ids = {
        row["candidate_id"] for row in candidates
    }

    golden_job_ids = {
        row["job_id"] for row in golden
    }

    existing_job_ids = {
        row["job_id"] for row in jobs
    }

    golden_resumes = {
        normalize_text(row["resume_text"])
        for row in golden
    }

    existing_resumes = {
        normalize_text(row["resume_text"])
        for row in candidates
    }

    candidate_overlap = (
        golden_candidate_ids & existing_candidate_ids
    )

    job_overlap = (
        golden_job_ids & existing_job_ids
    )

    resume_overlap = (
        golden_resumes & existing_resumes
    )

    print("Golden pairs:", len(golden))
    print("Existing candidates:", len(candidates))
    print("Existing jobs:", len(jobs))

    print("Candidate ID overlap:", len(candidate_overlap))
    print("Job ID overlap:", len(job_overlap))
    print("Exact normalized resume overlap:", len(resume_overlap))

    assert len(golden) == 120
    assert len(golden_candidate_ids) == 120
    assert len(golden_job_ids) == 12

    assert not candidate_overlap, "Candidate ID leakage detected."
    assert not job_overlap, "Job ID leakage detected."
    assert not resume_overlap, "Resume text leakage detected."

    print("Dataset separation checks passed.")


if __name__ == "__main__":
    main()
