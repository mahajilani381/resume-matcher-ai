
"""Generate reproducible synthetic recruitment datasets."""

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


SEED = 42

OUTPUT_DIR = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "synthetic"
)

CITIES = [
    "Lahore", "Karachi", "Islamabad",
    "Rawalpindi", "Faisalabad", "Multan",
    "Peshawar", "Quetta"
]

SKILL_VARIANTS = {
    "Python": ["Python", "python ", "PYTHON"],
    "SQL": ["SQL", "sql", "Sql "],
    "JavaScript": ["JavaScript", "javascript", "JS"],
    "Node.js": ["Node.js", "NodeJS", "nodejs"],
    "React": ["React", "ReactJS", "react"],
    "Machine Learning": ["Machine Learning", "ML", "machine learning"],
    "Git": ["Git", "git", "GIT"],
    "Excel": ["Excel", "MS Excel", "excel"],
    "FastAPI": ["FastAPI", "fastapi", "Fast API"],
    "Docker": ["Docker", "docker", "DOCKER"],
    "MATLAB": ["MATLAB", "Matlab", "matlab"],
    "C++": ["C++", "cpp", "c++"],
    "Data Analysis": ["Data Analysis", "data analysis", "Analytics"],
    "HTML": ["HTML", "html", "Html"],
    "CSS": ["CSS", "css", "Css"]
}

JOB_TITLES = [
    "Python Developer",
    "Data Analyst",
    "Machine Learning Engineer",
    "Software Engineer",
    "Backend Developer",
    "Frontend Developer",
    "Junior AI Engineer",
    "Electrical Engineer",
    "Graduate Trainee",
    "Full Stack Developer"
]

START_DATE = datetime(2026, 1, 1, tzinfo=timezone.utc)
END_DATE = datetime(2026, 6, 30, 23, 59, 59, tzinfo=timezone.utc)


def random_timestamp(rng, start, end):
    seconds = int((end - start).total_seconds())
    return start + timedelta(seconds=rng.randint(0, seconds))


def generate_dataset(seed=SEED, output_dir=OUTPUT_DIR):
    rng = random.Random(seed)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    skills = list(SKILL_VARIANTS)
    candidates = []
    jobs = []
    outcomes = []

    # Generate 300 synthetic candidates.
    for i in range(1, 301):
        years_exp = rng.choice(
            [0, 0, 0, 1, 2, 3, 4, 5, 7, 10]
        )

        skill_count = (
            rng.randint(1, 3)
            if years_exp == 0
            else rng.randint(3, 8)
        )

        selected = rng.sample(skills, skill_count)

        raw_skills = [
            rng.choice(SKILL_VARIANTS[skill])
            for skill in selected
        ]

        city = rng.choice(CITIES)

        profile = (
            "Fresh graduate seeking an entry-level role."
            if years_exp == 0
            else f"Professional with {years_exp} years of experience."
        )

        candidates.append({
            "candidate_id": f"C{i:04d}",
            "city": city,
            "years_exp": years_exp,
            "raw_skills": raw_skills,
            "resume_text": (
                f"{profile} Skills: {', '.join(raw_skills)}. "
                f"Based in {city}."
            )
        })

    # Generate 60 synthetic job postings.
    for i in range(1, 61):
        required = rng.sample(skills, rng.randint(2, 4))

        remaining = [
            skill for skill in skills
            if skill not in required
        ]

        preferred = rng.sample(remaining, 2)

        created = random_timestamp(
            rng, START_DATE, END_DATE - timedelta(days=1)
        )

        jobs.append({
            "job_id": f"J{i:03d}",
            "title": rng.choice(JOB_TITLES),
            "required_skills": required,
            "preferred_skills": preferred,
            "created_at": created.isoformat()
        })

    # Build a lookup for messy skill aliases.
    aliases = {
        variant.strip().lower(): canonical
        for canonical, variants in SKILL_VARIANTS.items()
        for variant in variants
    }

    # Generate 1,200 unique candidate-job applications.
    pairs = rng.sample(
        [(c, j) for c in range(300) for j in range(60)],
        1200
    )

    for candidate_index, job_index in pairs:
        candidate = candidates[candidate_index]
        job = jobs[job_index]

        normalized = {
            aliases[skill.strip().lower()]
            for skill in candidate["raw_skills"]
        }

        required = set(job["required_skills"])
        overlap = len(normalized & required) / len(required)

        probability = min(
            0.95,
            0.10 + 0.65 * overlap
            + 0.02 * candidate["years_exp"]
        )

        applied = random_timestamp(
            rng,
            datetime.fromisoformat(job["created_at"]),
            END_DATE
        )

        outcomes.append({
            "candidate_id": candidate["candidate_id"],
            "job_id": job["job_id"],
            "applied_at": applied.isoformat(),
            "shortlisted": int(rng.random() < probability)
        })

    datasets = {
        "candidates.jsonl": candidates,
        "jobs.jsonl": jobs,
        "outcomes.jsonl": outcomes
    }

    # Write consistent UTF-8 JSONL files.
    for filename, records in datasets.items():
        path = output_dir / filename

        with path.open(
            "w", encoding="utf-8", newline="\n"
        ) as file:
            for record in records:
                file.write(
                    json.dumps(record, sort_keys=True)
                    + "\n"
                )

    return datasets


if __name__ == "__main__":
    datasets = generate_dataset()

    print("Synthetic dataset generated successfully!")

    for filename, records in datasets.items():
        print(f"{filename}: {len(records)} records")

    print(f"Output directory: {OUTPUT_DIR}")
