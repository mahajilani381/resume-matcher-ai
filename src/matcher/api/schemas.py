"""Request and response schemas for the matching API."""

from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from matcher.safety.guardrails import (
    CareerAdvice,
    validate_job_skills,
)


MAX_TEXT_BYTES = 50 * 1024
MAX_SKILLS = 100


SkillName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=100,
    ),
]


class MatchRequest(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
    )

    candidate_resume: str = Field(
        min_length=1,
        max_length=MAX_TEXT_BYTES,
    )

    candidate_years_exp: float = Field(
        ge=0,
        allow_inf_nan=False,
    )

    job_title: str = Field(
        min_length=1,
        max_length=200,
    )

    required_skills: list[SkillName] = Field(
        max_length=MAX_SKILLS,
    )

    preferred_skills: list[SkillName] = Field(
        max_length=MAX_SKILLS,
    )

    @field_validator("candidate_resume", "job_title")
    @classmethod
    def validate_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Text cannot be blank.")

        if len(value.encode("utf-8")) > MAX_TEXT_BYTES:
            raise ValueError("Text exceeds the 50 KB limit.")

        return value.strip()

    @model_validator(mode="after")
    def validate_total_skills(self):
        total = (
            len(self.required_skills)
            + len(self.preferred_skills)
        )

        if total > MAX_SKILLS:
            raise ValueError(
                "Combined skill count cannot exceed 100."
            )

        self.required_skills = validate_job_skills(
            self.required_skills
        )

        self.preferred_skills = validate_job_skills(
            self.preferred_skills
        )

        return self


class MatchResponse(BaseModel):
    score: float = Field(ge=0, le=100)
    matched_required: list[str]
    missing_required: list[str]
    model_version: str
    latency_ms: float = Field(ge=0)
    request_id: str
    career_tips: CareerAdvice


class HealthResponse(BaseModel):
    status: str
    model_version: str