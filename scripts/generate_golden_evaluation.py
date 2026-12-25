
"""Generate a deterministic synthetic golden evaluation dataset."""

import json
import random
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data/evaluation/golden_eval_v1.jsonl"
TAXONOMY = ROOT / "data/taxonomy.json"

SEED = 42

ROLES = [
    {
        "family": "AI/ML",
        "title": "Machine Learning Engineer",
        "required": ["python", "pytorch", "machine-learning", "numpy"],
        "preferred": ["docker", "git"],
        "transferable": ["tensorflow"],
        "adjacent": ["python", "pandas"],
        "negative": ["matlab", "excel"],
        "domain": "predictive modeling and model deployment",
    },
    {
        "family": "Backend",
        "title": "Backend Developer",
        "required": ["python", "fastapi", "sql", "rest-api"],
        "preferred": ["pytest", "docker"],
        "transferable": ["django"],
        "adjacent": ["python", "pandas"],
        "negative": ["java", "spring-boot"],
        "domain": "web services and database integration",
    },
    {
        "family": "Frontend",
        "title": "Frontend Developer",
        "required": ["javascript", "react", "typescript", "css"],
        "preferred": ["vite", "git"],
        "transferable": ["vuejs"],
        "adjacent": ["html", "javascript"],
        "negative": ["java", "spring-boot"],
        "domain": "responsive interfaces and reusable components",
    },
    {
        "family": "Data",
        "title": "Data Analyst",
        "required": ["python", "sql", "pandas", "numpy"],
        "preferred": ["power-bi", "tableau"],
        "transferable": ["r"],
        "adjacent": ["python", "excel"],
        "negative": ["excel", "google-sheets"],
        "domain": "data analysis and business reporting",
    },
]

CONTEXTS = [
    "education services",
    "retail operations",
    "logistics management",
]

EVIDENCE = [
    "Prepared structured documentation describing the project objectives, implementation decisions, expected behavior and known limitations.",
    "Reviewed input quality and investigated unexpected outputs before recording observations and proposing suitable improvements.",
    "Worked with project requirements and maintained clear records of completed activities, unresolved issues and planned follow-up tasks.",
    "Presented findings to reviewers and incorporated feedback into the final project report while maintaining reproducible working procedures.",
    "Organized project deliverables into manageable stages and documented the reasoning behind important technical decisions.",
    "Compared alternative approaches using defined acceptance criteria and recorded the strengths and limitations of each approach.",
    "Maintained consistent project records and prepared demonstrations explaining the implemented functionality and observed results.",
    "Reviewed completed work against the original requirements and identified opportunities for improving reliability and maintainability.",
    "Prepared examples demonstrating expected behavior and documented unusual conditions that required additional investigation.",
]


def display_skill(skill):
    """Convert canonical identifiers into readable aliases."""
    special = {
        "r": "R",
        "sql": "SQL",
        "rest-api": "REST API",
        "power-bi": "Power BI",
        "google-sheets": "Google Sheets",
        "spring-boot": "Spring Boot",
        "machine-learning": "machine learning",
    }
    return special.get(skill, skill)


def skill_text(skills):
    return ", ".join(display_skill(skill) for skill in skills)


def label_distribution(family_index, job_index):
    """Return ten predetermined labels for each job."""
    if job_index == 0:
        return [3] * 3 + [2] * 2 + [1] * 2 + [0] * 3

    if job_index == 1:
        return [3] * 3 + [2] * 3 + [1] * 2 + [0] * 2

    if family_index < 2:
        return [3] * 2 + [2] * 2 + [1] * 3 + [0] * 3

    return [3] * 2 + [2] * 3 + [1] * 3 + [0] * 2


def candidate_skills(role, label, variant):
    """Assign skills using predefined relevance scenarios."""
    required = role["required"]
    preferred = role["preferred"]

    if label == 3:
        return required + preferred[:1 + variant % 2]

    if label == 2:
        return [
            skill for index, skill in enumerate(required)
            if index != 1
        ] + role["transferable"] + preferred

    if label == 1:
        return role["adjacent"]

    return role["negative"] + preferred


def make_resume(
    role, skills, label, years, sparse, context, rng
):
    """Create synthetic resume text without real personal data."""
    if label == 3:
        evidence = (
            f"Completed an end-to-end project involving "
            f"{role['domain']} for {context}. "
            "Implemented, tested and delivered a working solution."
        )
    elif label == 2:
        evidence = (
            f"Completed a related project for {context}. "
            "Demonstrated transferable implementation experience."
        )
    elif label == 1:
        evidence = (
            f"Completed foundational exercises for {context}. "
            "Practical experience is limited to introductory work."
        )
    else:
        evidence = (
            f"Worked on projects for {context} using an "
            "alternative technical stack."
        )

    resume = (
        f"Target role: {role['title']}. "
        f"Professional experience: {years} years. "
        f"Technical skills: {skill_text(skills)}. "
        f"{evidence}"
    )

    if not sparse:
        paragraphs = EVIDENCE.copy()
        rng.shuffle(paragraphs)
        resume += " " + " ".join(paragraphs)

    return resume


def generate_dataset():
    """Generate 120 deterministic candidate-job pairs."""
    rng = random.Random(SEED)
    records = []

    taxonomy = json.loads(
        TAXONOMY.read_text(encoding="utf-8")
    )

    for family_index, role in enumerate(ROLES):
        all_skills = (
            role["required"]
            + role["preferred"]
            + role["transferable"]
            + role["adjacent"]
            + role["negative"]
        )

        assert set(all_skills).issubset(taxonomy)

        for job_index, context in enumerate(CONTEXTS):
            job_id = f"GOLD-J{family_index + 1}-{job_index + 1}"
            minimum_years = 3 if job_index == 2 else 0

            description = (
                f"{role['title']} for {context}. "
                f"Responsibilities include {role['domain']}. "
                f"Required skills: {skill_text(role['required'])}. "
                f"Preferred skills: {skill_text(role['preferred'])}. "
                f"Minimum professional experience: "
                f"{minimum_years} years."
            )

            labels = label_distribution(
                family_index, job_index
            )
            rng.shuffle(labels)

            if minimum_years:
                eligible = [
                    i for i, label in enumerate(labels)
                    if label <= 1
                ]
            else:
                eligible = list(range(10))

            fresh_indices = set(rng.sample(eligible, 4))
            sparse_indices = set(rng.sample(range(10), 3))

            for index, label in enumerate(labels):
                fresh = index in fresh_indices
                sparse = index in sparse_indices

                years = 0 if fresh else rng.randint(3, 7)
                seniority_gap = years < minimum_years

                skills = candidate_skills(
                    role, label, index
                )

                resume = make_resume(
                    role,
                    skills,
                    label,
                    years,
                    sparse,
                    context,
                    rng,
                )

                reasons = {
                    3: "Complete mandatory stack and practical evidence.",
                    2: "Transferable framework or tool with a minor gap.",
                    1: "Relevant foundations but substantial skill gaps.",
                    0: "Similar target title with incompatible core stack.",
                }

                reason = reasons[label]

                if seniority_gap:
                    reason += " Required experience is also missing."

                record = {
                    "pair_id": f"GOLD-P{len(records) + 1:03d}",
                    "candidate_id": f"GOLD-C{len(records) + 1:03d}",
                    "job_id": job_id,
                    "role_family": role["family"],
                    "resume_text": resume,
                    "job_description": description,
                    "required_skills": role["required"],
                    "preferred_skills": role["preferred"],
                    "candidate_years": years,
                    "required_years": minimum_years,
                    "relevance_label": label,
                    "hard_negative": label == 0,
                    "experience_group": (
                        "fresh_graduate" if fresh else "experienced"
                    ),
                    "resume_length_group": (
                        "short" if sparse else "long"
                    ),
                    "seniority_gap": seniority_gap,
                    "label_reason": reason,
                }

                records.append(record)

    return records


def validate_dataset(records):
    """Check the planned benchmark composition."""
    assert len(records) == 120

    assert len({
        row["pair_id"] for row in records
    }) == 120

    assert len({
        row["candidate_id"] for row in records
    }) == 120

    assert Counter(
        row["relevance_label"] for row in records
    ) == {0: 30, 1: 28, 2: 30, 3: 32}

    assert Counter(
        row["role_family"] for row in records
    ) == {
        "AI/ML": 30,
        "Backend": 30,
        "Frontend": 30,
        "Data": 30,
    }

    jobs = Counter(row["job_id"] for row in records)

    assert len(jobs) == 12
    assert all(count == 10 for count in jobs.values())

    assert sum(
        row["hard_negative"] for row in records
    ) == 30

    assert sum(
        row["experience_group"] == "fresh_graduate"
        for row in records
    ) == 48

    assert sum(
        row["resume_length_group"] == "short"
        for row in records
    ) == 36

    assert sum(
        row["seniority_gap"] for row in records
    ) >= 12

    for row in records:
        words = len(row["resume_text"].split())

        if row["resume_length_group"] == "short":
            assert words < 150
        else:
            assert words >= 150

        assert row["relevance_label"] in {0, 1, 2, 3}


def main():
    records = generate_dataset()
    validate_dataset(records)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    if OUTPUT.with_suffix(".sha256").exists():
        raise RuntimeError(
            "Benchmark checksum exists. "
            "Do not overwrite a frozen dataset."
        )

    with OUTPUT.open(
        "w", encoding="utf-8", newline="\n"
    ) as file:
        for record in records:
            file.write(
                json.dumps(record, sort_keys=True) + "\n"
            )

    print("Golden evaluation dataset generated.")
    print("Total pairs:", len(records))
    print("Unique jobs:", len({
        row["job_id"] for row in records
    }))
    print("Label distribution:", dict(sorted(Counter(
        row["relevance_label"] for row in records
    ).items())))
    print("Hard negatives:", sum(
        row["hard_negative"] for row in records
    ))
    print("Fresh graduates:", sum(
        row["experience_group"] == "fresh_graduate"
        for row in records
    ))
    print("Sparse resumes:", sum(
        row["resume_length_group"] == "short"
        for row in records
    ))
    print("Seniority gaps:", sum(
        row["seniority_gap"] for row in records
    ))
    print("Dataset composition checks passed.")
    print("Saved to:", OUTPUT)


if __name__ == "__main__":
    main()
