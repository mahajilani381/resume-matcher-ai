
"""Pure keyword-overlap baseline for resume-job matching."""

from matcher.taxonomy.normalizer import extract_skills


def keyword_match_score(
    resume_text: str,
    required_skills: list[str],
    preferred_skills: list[str],
) -> float:
    """Return the percentage of requested skills found in a resume."""

    candidate_skills = set(
        extract_skills(resume_text)["canonical_skills"]
    )

    job_skills = set(required_skills) | set(preferred_skills)

    if not job_skills:
        return 0.0

    matched_skills = candidate_skills & job_skills

    score = (
        len(matched_skills) / len(job_skills)
    ) * 100.0

    return round(score, 4)
