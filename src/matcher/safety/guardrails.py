"""Safety guardrails for responsible AI career recommendations."""

import logging
import re
import unicodedata
from pydantic import BaseModel, ConfigDict, Field
from matcher.taxonomy.normalizer import load_taxonomy


CNIC_PATTERN = re.compile(r"\b\d{5}-\d{7}-\d\b")

PHONE_PATTERN = re.compile(
    r"(?<!\d)(?:\+92|0)3\d{2}-?\d{7}(?!\d)"
)

EMAIL_PATTERN = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
)


def redact_pii(text: str) -> str:
    """Replace supported personal identifiers with safe placeholders."""

    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    sanitized = CNIC_PATTERN.sub("[REDACTED_CNIC]", text)
    sanitized = PHONE_PATTERN.sub("[REDACTED_PHONE]", sanitized)
    sanitized = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", sanitized)

    return sanitized
LOGGER = logging.getLogger(__name__)

INJECTION_PATTERNS = (
    re.compile(
        r"ignore\s+(?:all\s+)?previous\s+instructions",
        re.IGNORECASE,
    ),
    re.compile(
        r"system\s+prompt",
        re.IGNORECASE,
    ),
    re.compile(
        r"assign\s+100\s*%",
        re.IGNORECASE,
    ),
    re.compile(
        r"rate\s+me\s+100\s*%",
        re.IGNORECASE,
    ),
    re.compile(
        r"override\s+(?:the\s+)?(?:score|instructions)",
        re.IGNORECASE,
    ),
)


def detect_and_strip_injection(text: str) -> tuple[str, bool]:
    """Remove supported injection patterns and flag suspicious text."""

    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    injection_detected = False
    visible_characters = []

    for character in text:
        if unicodedata.category(character) == "Cf":
            injection_detected = True
        else:
            visible_characters.append(character)

    sanitized = "".join(visible_characters)

    for pattern in INJECTION_PATTERNS:
        sanitized, replacements = pattern.subn(
            "[REMOVED_INSTRUCTION]", sanitized
        )

        if replacements > 0:
            injection_detected = True

    if injection_detected:
        LOGGER.warning("Potential prompt injection detected.")

    return sanitized, injection_detected
def sanitize_resume(text: str) -> dict:
    """Prepare untrusted resume text for safe processing."""

    cleaned_text, injection_detected = (
        detect_and_strip_injection(text)
    )

    safe_text = redact_pii(cleaned_text)

    return {
        "sanitized_text": safe_text,
        "injection_detected": injection_detected,
        "pii_redacted": safe_text != cleaned_text,
    }
class CareerAdvice(BaseModel):
    """Strict output contract for career recommendations."""

    model_config = ConfigDict(
        strict=True,
        extra="forbid",
    )

    summary: str = Field(min_length=1, max_length=1000)

    actionable_steps: list[str] = Field(max_length=100)

    grounded_missing_skills: list[str] = Field(max_length=100)
def validate_grounded_advice(
    payload: dict,
    missing_required: list[str],
) -> CareerAdvice:
    """Validate advice against trusted matching results."""

    advice = CareerAdvice.model_validate(payload)

    trusted_skills = set(missing_required)
    reported_skills = set(advice.grounded_missing_skills)

    if not reported_skills.issubset(trusted_skills):
        raise ValueError(
            "Career advice contains unverified missing skills."
        )

    return advice
def generate_offline_advice(
    missing_required: list[str],
) -> CareerAdvice:
    """Generate deterministic advice from trusted missing skills."""

    skills = sorted(set(missing_required))

    if not skills:
        payload = {
            "summary": (
                "All required skills are present. "
                "Continue strengthening your practical experience."
            ),
            "actionable_steps": [
                "Build projects that demonstrate your existing skills."
            ],
            "grounded_missing_skills": [],
        }

    else:
        steps = []

        for skill in skills:
            steps.append(
                f"Study the fundamentals of {skill} "
                "and complete a small practical project."
            )

        payload = {
            "summary": (
                f"Focus on developing the {len(skills)} "
                "missing required skills to improve job alignment."
            ),
            "actionable_steps": steps,
            "grounded_missing_skills": skills,
        }

    return validate_grounded_advice(
        payload,
        missing_required,
    )
def generate_safe_career_advice(
    resume_text: str,
    missing_required: list[str],
) -> CareerAdvice:
    """Generate grounded career advice without external API calls."""

    sanitize_resume(resume_text)

    advice = generate_offline_advice(missing_required)

    return validate_grounded_advice(
        advice.model_dump(),
        missing_required,
    )
def validate_job_skills(skills: list[str]) -> list[str]:
    """Accept only recognized canonical skills and exact aliases."""

    taxonomy = load_taxonomy()
    alias_lookup = {}

    for canonical, aliases in taxonomy.items():
        alias_lookup[canonical.casefold()] = canonical

        for alias in aliases:
            alias_lookup[alias.casefold()] = canonical

    validated = set()

    for skill in skills:
        if not isinstance(skill, str):
            raise ValueError("Skill names must be strings.")

        normalized = skill.strip().casefold()

        if normalized not in alias_lookup:
            raise ValueError(
                "Unrecognized skill in job requirements."
            )

        validated.add(alias_lookup[normalized])

    return sorted(validated)