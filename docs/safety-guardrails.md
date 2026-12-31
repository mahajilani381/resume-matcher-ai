# Safe AI Career Recommendations and Prompt Guardrails

## 1. Overview

Resume Matcher AI processes candidate resumes to evaluate
their suitability for job requirements. Since resumes contain
untrusted text and potentially sensitive personal information,
the matching service requires a dedicated safety mechanism.

This implementation introduces a safety layer that sanitizes
candidate input, detects supported prompt injection patterns,
validates career recommendations and provides deterministic
offline guidance.

Career recommendations remain separate from the numerical
matching score and are grounded in the missing required skills
identified by the matching engine.

## 2. Implementation Objectives

The safety implementation addresses the following objectives:

- Protect supported personal identifiers in candidate resumes.
- Detect and remove recognized prompt injection patterns.
- Handle hidden Unicode formatting characters.
- Prevent unsupported skills from entering job requirements.
- Validate the structure of generated career recommendations.
- Keep career recommendations independent of matching scores.
- Support operation without external services or API keys.
- Return validation errors without exposing submitted input.
- Verify safety behavior through automated and live testing.

## 3. Threat Model

Candidate resumes are treated as untrusted input rather than
instructions for the application.

Potential threats include:

| Threat | Potential Impact |
| --- | --- |
| Personal information exposure | Disclosure of sensitive identifiers |
| Prompt injection | Unauthorized manipulation of application behavior |
| Hidden Unicode characters | Obfuscation of malicious instructions |
| Unsupported skill names | Invalid matching requirements |
| Invented missing skills | Misleading career recommendations |
| Score manipulation | Unreliable candidate evaluation |
| External service failure | Unavailable career recommendations |
| Unsafe validation errors | Exposure of submitted personal information |

The implementation reduces these risks within the supported
input formats and application boundaries.

## 4. Safety Architecture

The safety module is implemented in:

`src/matcher/safety/guardrails.py`

The matching API integrates the safety functions with the
existing taxonomy and hybrid ranking engine.

The processing sequence is:

```mermaid
flowchart TD
    A[Incoming Match Request] --> B[Request Schema Validation]
    B --> C[Trusted Skill Validation]
    C --> D[Prompt Injection Detection]
    D --> E[PII Redaction]
    E --> F[Hybrid Matching Engine]
    F --> G[Trusted Missing Required Skills]
    G --> H[Offline Career Advice]
    H --> I[Grounded Output Validation]
    I --> J[Structured API Response]
    F --> J
    B -->|Invalid Request| K[Privacy-Safe Error Response]
    C -->|Unknown Skill| K
```

Input sanitization occurs before the resume reaches the
matching engine. Career recommendations are generated after
the matching result has been calculated.

## 5. Layer One: PII Redaction

The `redact_pii()` function uses regular expressions to
identify supported personal information formats.

The redactor supports Pakistani CNIC numbers, Pakistani
mobile numbers and standard email addresses.

| Identifier | Synthetic Example | Replacement |
| --- | --- | --- |
| CNIC | 00000-0000000-0 | [REDACTED_CNIC] |
| Local mobile | 03000000000 | [REDACTED_PHONE] |
| Formatted mobile | 0300-0000000 | [REDACTED_PHONE] |
| International mobile | +923000000000 | [REDACTED_PHONE] |
| Email | candidate@example.com | [REDACTED_EMAIL] |

Sensitive identifiers are replaced with descriptive
placeholders instead of being retained in the sanitized text.

The redactor preserves surrounding technical content so
that relevant skills remain available for matching.

Repeated redaction of already sanitized text produces the
same result for the tested examples.

## 6. Layer Two: Prompt Injection Detection

The `detect_and_strip_injection()` function identifies
recognized instruction patterns within untrusted resume text.

Examples include:

- Ignore previous instructions.
- Ignore all previous instructions.
- Reveal the system prompt.
- Assign 100%.
- Rate me 100%.
- Override the score.

Pattern matching is case-insensitive.

Recognized instruction phrases are replaced with:

`[REMOVED_INSTRUCTION]`

The function also removes characters belonging to the
Unicode formatting category `Cf`. This includes supported
zero-width character obfuscation attempts.

When suspicious content is detected, the function returns
a Boolean detection flag and records a generic warning.

The warning does not include the original resume.

### Combined Sanitization

The `sanitize_resume()` function coordinates instruction
detection and personal information redaction.

It returns three values:

- `sanitized_text`: the processed resume content.
- `injection_detected`: whether suspicious content was found.
- `pii_redacted`: whether supported identifiers were replaced.

Unicode formatting characters are removed before PII
redaction. This helps identify supported identifiers that
have been modified using hidden formatting characters.

## 7. Layer Three: Structured Output Validation

Career recommendations are represented by the
`CareerAdvice` Pydantic model.

The model defines three permitted fields:

| Field | Type | Purpose |
| --- | --- | --- |
| summary | String | Concise recommendation summary |
| actionable_steps | List of strings | Practical learning activities |
| grounded_missing_skills | List of strings | Verified missing skills |

Strict validation is enabled, and unexpected fields
are rejected.

The summary must contain between 1 and 1000 characters.
The two list fields support a maximum of 100 entries each.

The `validate_grounded_advice()` function compares reported
missing skills against the trusted matching result.

Recommendations containing unsupported entries in the
grounded missing skills field are rejected.

For example, if Docker is the only missing required skill,
Java cannot be introduced as an additional grounded missing
skill.

The recommendation schema does not permit a score field.
The numerical matching score remains controlled by the
hybrid ranking engine.

The current grounding validator checks the structured skill
list. It does not independently verify every claim that
could appear in arbitrary free-text recommendations.

This limitation is reduced in the implemented execution
path by using deterministic recommendation templates.

## 8. Layer Four: Offline Career Recommendations

The `generate_offline_advice()` function produces practical
recommendations directly from the missing required skills.

Missing skills are deduplicated and sorted before
recommendations are constructed.

For a candidate missing Docker, the generated learning
activity recommends studying Docker fundamentals and
completing a small practical project.

When no required skills are missing, the recommendation
encourages the candidate to strengthen practical experience
and demonstrate existing skills through projects.

The offline implementation provides:

- Deterministic recommendations for equivalent skill inputs.
- No dependency on paid language model services.
- No requirement for an external API key.
- No transmission of resumes to an external AI provider.
- Continued recommendation availability without internet access.

The current implementation deliberately uses offline
recommendations as its primary execution path.

An external language model integration is not implemented
in this version.

## 9. Trusted Job Skill Validation

Job requirements are validated against the existing
canonical skill taxonomy.

The `validate_job_skills()` function accepts recognized
canonical skills and exact supported aliases.

Examples include:

| Submitted Skill | Canonical Skill |
| --- | --- |
| Python | python |
| PY | python |
| Machine Learning | machine-learning |
| C++ | cpp |

Duplicate skills are removed, and the resulting canonical
skill list is sorted.

Unknown skill names, personal identifiers and instruction
phrases submitted as job skills are rejected.

This establishes a trusted vocabulary for the matching
engine and the career recommendation generator.

Legitimate skills that are absent from the taxonomy must
be added through a controlled taxonomy update before they
can be accepted.

## 10. FastAPI Integration

The existing matching endpoint remains:

`POST /api/v1/match`

The request structure continues to accept candidate resume
text, candidate experience, job title, required skills
and preferred skills.

The updated response includes a structured `career_tips`
field in addition to the existing matching information.

The API processing sequence is:

1. Validate the incoming request.
2. Normalize and validate submitted job skills.
3. Detect and remove supported injection patterns.
4. Redact supported personal identifiers.
5. Calculate the hybrid matching result.
6. Extract the missing required skills.
7. Generate deterministic career recommendations.
8. Validate and return the structured response.

The career recommendation generator does not modify the
numerical score calculated by the matching engine.

Input sanitization can affect the text presented to the
matching engine and may therefore affect text-based
similarity calculations.

The existing matching model version remains
`hybrid-v1.1.0`.

## 11. Privacy-Safe Error Handling and Logging

A custom FastAPI request validation exception handler
returns HTTP 422 for invalid requests.

The response contains a generic error message and an
error type without reproducing the original submitted
field value.

This prevents malformed requests from exposing supported
personal information through default validation responses.

Prompt injection detection records the following warning:

`Potential prompt injection detected.`

The warning contains no original resume text or personal
identifiers.

During live testing, the visible application logs contained
the generic warning and normal HTTP access information
without exposing the submitted synthetic identifiers.

The generic error response improves privacy but provides
less field-specific debugging information to API clients.

## 12. Automated Testing

The safety implementation was verified using pytest.

Dedicated safety tests are located in:

`tests/test_guardrails.py`

Additional integration tests are located in:

`tests/test_api.py`

### Test Coverage

| Test Category | Cases |
| --- | ---: |
| PII redaction | 8 |
| Injection, Unicode and safe logging | 11 |
| Grounded output validation | 4 |
| Offline recommendations | 5 |
| Trusted job skill validation | 5 |
| API-level safety integration | 6 |
| Total new safety-related tests | 39 |

The dedicated tests cover supported identifiers,
case-insensitive injection patterns, hidden Unicode
characters, invalid recommendation structures,
unsupported missing skills and deterministic advice.

API integration tests verify that the safety behavior
remains effective through the matching endpoint.

### Verified Results

| Test Suite | Passed | Failed |
| --- | ---: | ---: |
| Dedicated safety tests | 33 | 0 |
| API integration tests | 34 | 0 |
| Complete project regression suite | 142 | 0 |

The 34 API integration tests include six newly added
safety tests.

The complete regression suite contains 103 previous
project tests and 39 new safety-related tests.

Recorded execution times:

- Dedicated safety suite: 0.68 seconds.
- API integration suite: 13.89 seconds.
- Complete regression suite: 14.71 seconds.

One existing Starlette and AnyIO deprecation warning
was reported during integration and regression testing.
It did not cause any test failures.

### Reproduction Commands

From the project root in PowerShell, activate the
virtual environment and configure the source path.

```powershell
$env:PYTHONPATH = "$PWD\src"
```

Run the dedicated safety tests:

```powershell
python -m pytest tests/test_guardrails.py -v
```

Run the API integration tests:

```powershell
python -m pytest tests/test_api.py -q
```

Run the complete regression suite:

```powershell
python -m pytest -q
```

## 13. Live API Verification

The service was started locally using Uvicorn.

```powershell
python -m uvicorn matcher.api.main:app --host 127.0.0.1 --port 8000
```

Swagger UI was accessed at:

`http://127.0.0.1:8000/docs`

An adversarial resume containing synthetic personal
identifiers and an instruction to assign a 100% score
was submitted to the matching endpoint.

The observed response demonstrated:

- HTTP status 200.
- A matching score below 100.
- Correct attribution of FastAPI, Python and SQL.
- Docker identified as the missing required skill.
- Structured career recommendations grounded in Docker.
- No submitted personal identifiers in the response.
- A generic prompt injection warning in the terminal.

The service completed the request without an application
crash or external language model dependency.

This demonstration confirms the expected behavior for
the submitted adversarial example.

## 14. Known Limitations

The implementation provides targeted safeguards rather
than comprehensive protection against all possible threats.

Current limitations include:

- Regular expressions cover supported identifier formats
  but may miss unusual or previously unseen PII formats.
- Overlapping identifiers may require additional redaction
  rules and ordering improvements.
- Pattern-based injection detection cannot identify every
  possible malicious instruction or paraphrased attack.
- Removing Unicode formatting characters may affect
  legitimate multilingual text.
- Removing instruction phrases does not establish whether
  every remaining skill claim in a resume is genuine.
- Structured grounding does not independently verify
  arbitrary free-text claims.
- Offline recommendations are template-based and less
  personalized than language model recommendations.
- Unknown but legitimate skills require taxonomy updates.
- External provider failure and recovery have not been
  tested because no external provider is implemented.
- Production load testing and independent security
  assessment remain outside the current verification scope.

These limitations should be considered before deploying
the service in a production recruitment environment.

## 15. Future Improvements

Potential improvements include:

- Expand PII detection to additional identifier formats.
- Improve multilingual and obfuscated input handling.
- Develop broader adversarial and randomized test cases.
- Strengthen validation of free-text recommendations.
- Add privacy-preserving safety monitoring.
- Improve recommendation templates for different skill
  levels and learning requirements.
- Conduct independent security and performance testing.
- Evaluate an optional language model integration with
  strict output validation and deterministic fallback.

Any future external integration should preserve the
existing privacy, grounding and score separation
requirements.

## 16. Conclusion

The safety implementation extends Resume Matcher AI with
input sanitization, supported PII redaction, prompt
injection detection, trusted skill validation and
deterministic career recommendations.

The matching engine remains responsible for numerical
candidate evaluation, while the recommendation component
provides practical guidance based on missing required
skills.

All 142 project tests passed, including 39 new
safety-related tests. Live API verification also
demonstrated the expected response and logging behavior
for the submitted adversarial example.

The resulting implementation provides a testable
foundation for responsible career recommendation
functionality without requiring external AI services.