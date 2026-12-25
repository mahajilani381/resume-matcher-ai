
"""Extract and normalize technical skills from resume text."""

import json
import re
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, Field


TAXONOMY_PATH = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "taxonomy.json"
)

TOKEN_CHARS = r"A-Za-z0-9_+#."


class SkillExtractionResult(BaseModel):
    """Validated output of the skill extraction process."""

    canonical_skills: list[str] = Field(default_factory=list)
    matched_aliases: dict[str, list[str]] = Field(
        default_factory=dict
    )


@lru_cache(maxsize=1)
def load_taxonomy() -> dict[str, list[str]]:
    """Load the external JSON skill taxonomy."""

    with TAXONOMY_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


@lru_cache(maxsize=1)
def build_patterns() -> dict[str, re.Pattern[str]]:
    """Compile safe, reusable skill-matching patterns."""

    patterns = {}

    for canonical, aliases in load_taxonomy().items():
        ordered_aliases = sorted(
            set(aliases),
            key=lambda alias: (-len(alias), alias),
        )

        escaped_aliases = [
            re.escape(alias) for alias in ordered_aliases
        ]

        alternatives = "|".join(escaped_aliases)

        pattern = (
            rf"(?<![{TOKEN_CHARS}])"
            rf"(?:{alternatives})"
            rf"(?![A-Za-z0-9_+#]|\.[A-Za-z0-9_+#])"
        )

        patterns[canonical] = re.compile(
            pattern,
            flags=re.IGNORECASE,
        )

    return patterns


def extract_skills(text: str) -> dict:
    """Return unique canonical skills and original aliases."""

    if not isinstance(text, str):
        raise TypeError("Resume text must be a string.")

    if not text.strip():
        return SkillExtractionResult().model_dump()

    matched_aliases: dict[str, list[str]] = {}

    for canonical, pattern in build_patterns().items():
        matches = set()

        for match in pattern.finditer(text):
            alias = match.group(0)

            # Require uppercase for ambiguous short aliases.
            if alias.lower() in {"go", "c", "r", "ai"}:
                expected = "Go" if alias.lower() == "go" else alias.upper()

                if alias not in {expected, expected.upper()}:
                    continue

            matches.add(alias)

        if matches:
            matched_aliases[canonical] = sorted(matches)

    canonical_skills = sorted(matched_aliases)

    result = SkillExtractionResult(
        canonical_skills=canonical_skills,
        matched_aliases={
            skill: matched_aliases[skill]
            for skill in canonical_skills
        },
    )

    return result.model_dump()
