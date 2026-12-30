"""Prepare technical documents for startup TF-IDF fitting."""

import json
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[3]
JOBS_PATH = ROOT / "data" / "synthetic" / "jobs.jsonl"

TRAINING_CUTOFF = datetime.fromisoformat(
    "2026-05-01T00:00:00+00:00"
)


def load_training_documents() -> list[str]:
    documents = []

    with JOBS_PATH.open("r", encoding="utf-8") as source:
        for line in source:
            if not line.strip():
                continue

            job = json.loads(line)
            created_at = datetime.fromisoformat(
                job["created_at"]
            )

            if created_at >= TRAINING_CUTOFF:
                continue

            terms = [
                job["title"],
                *job["required_skills"],
                *job["preferred_skills"],
            ]

            document = " ".join(terms).strip()

            if document:
                documents.append(document)

    if not documents:
        raise ValueError("No training documents available.")

    return documents