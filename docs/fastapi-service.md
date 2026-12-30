# Resume Matcher AI — FastAPI Service

## 1. Overview

The FastAPI service exposes the hybrid resume matching
engine through a REST API. It accepts candidate information
and job skill requirements, calculates a matching score,
and identifies matched and missing mandatory skills.

The service includes strict request validation, automatic
API documentation, startup model initialization, and
automated integration tests.

## 2. Service Architecture

The matching workflow consists of the following stages:

1. Receive the incoming HTTP request.
2. Validate the payload using Pydantic v2.
3. Normalize the supplied skill names.
4. Extract technical skills from the candidate resume.
5. Calculate the hybrid matching score.
6. Generate skill attribution and processing metadata.
7. Return a structured JSON response.

The API separates request validation, skill normalization,
ranking logic, and text similarity into dedicated modules.

## 3. Application Lifecycle

The FastAPI lifespan context manager initializes the
matching resources before the application accepts requests.

During startup, the service:

- Loads the ranking configuration.
- Initializes the skill normalization patterns.
- Loads the training documents.
- Fits the TF-IDF vectorizer.
- Stores the fitted model in application state.

Incoming requests reuse the initialized model rather than
fitting a new vectorizer for each comparison.

The integration tests verify that repeated requests reuse
the same model instance without calling fit or fit_transform.

## 4. Installation and Startup

Python 3.12 is used for local development.

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

For Windows PowerShell, configure the source directory:

```powershell
$env:PYTHONPATH = "$PWD\src"
```

Start the application:

```bash
python -m uvicorn matcher.api.main:app --host 127.0.0.1 --port 8000
```

The application is available locally at:

http://127.0.0.1:8000

## 5. API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | /healthz | Check service availability |
| POST | /api/v1/match | Calculate resume-job compatibility |
| GET | /docs | Interactive Swagger documentation |
| GET | /redoc | Alternative API documentation |
| GET | /openapi.json | Machine-readable API specification |

## 6. Request Schema

The matching endpoint accepts the following JSON payload:

```json
{
    "candidate_resume": "BSCS grad skilled in Python, SQL, FastAPI, Git.",
    "candidate_years_exp": 1.5,
    "job_title": "Junior AI Engineer",
    "required_skills": [
        "python",
        "fastapi",
        "sql",
        "docker"
    ],
    "preferred_skills": [
        "pytest",
        "redis"
    ]
}
```

A reusable request example is available at:

`examples/match-request.json`

## 7. Input Validation

Pydantic v2 validates incoming requests before the
matching engine is executed.

| Field | Validation rule |
|-------|-----------------|
| candidate_resume | Non-blank string, maximum 51,200 UTF-8 bytes |
| candidate_years_exp | Non-negative, finite numeric value |
| job_title | Non-blank string, maximum 200 characters |
| required_skills | List of valid skill strings |
| preferred_skills | List of valid skill strings |
| Individual skill | Between 1 and 100 characters after trimming |
| Combined skill count | Maximum 100 entries |

Unexpected fields are rejected.

Invalid request types, missing fields, blank values,
and oversized inputs return HTTP 422.

The text limit is interpreted as 50 KiB, equivalent
to 51,200 bytes. UTF-8 byte validation prevents
multibyte text from bypassing this restriction.

## 8. Matching Strategy

The API uses the existing hybrid ranking engine.

| Scoring component | Weight |
|-------------------|--------|
| Required skill coverage | 55% |
| Preferred skill coverage | 20% |
| TF-IDF text similarity | 15% |
| Experience component | 10% |

The weights are maintained in:

`config/ranking_weights.json`

When mandatory skill coverage falls below 50%,
the final matching score is capped at 55.

The API returns matched and missing mandatory skills
to make the final result easier to interpret.

## 9. Response Schema

The following response was obtained during the live
cURL demonstration:

```json
{
    "score": 53.5133,
    "matched_required": [
        "fastapi",
        "python",
        "sql"
    ],
    "missing_required": [
        "docker"
    ],
    "model_version": "hybrid-v1.1.0",
    "latency_ms": 4.16,
    "request_id": "req_c6b76808cf2e4d5bb89e0e904f59712f"
}
```

The response identifies three matched mandatory skills
and one missing mandatory skill.

Each request receives a unique identifier. The model
version identifies the ranking implementation used,
while latency records processing time within the endpoint.

## 10. cURL Demonstration

With the server running, execute the following command
from a second PowerShell terminal:

```powershell
curl.exe -i -X POST "http://127.0.0.1:8000/api/v1/match" -H "Content-Type: application/json" --data-binary "@examples/match-request.json"
```

The live request returned HTTP 200 OK.

The health endpoint can be checked using:

```powershell
curl.exe -i "http://127.0.0.1:8000/healthz"
```

Expected health response:

```json
{
    "status": "ok",
    "model_version": "hybrid-v1.1.0"
}
```

Both endpoints returned HTTP 200 during local verification.

## 11. Swagger and OpenAPI

Interactive API documentation is available at:

http://127.0.0.1:8000/docs

Swagger allows users to inspect request and response
schemas and execute API requests directly.

A valid matching request was successfully executed
through Swagger. A request containing an invalid
experience value returned HTTP 422.

The OpenAPI specification is available at:

http://127.0.0.1:8000/openapi.json

## 12. Automated Testing

Integration tests use FastAPI TestClient and pytest.

The tests cover:

- Health endpoint availability.
- Successful matching requests.
- Matched and missing skill attribution.
- Unique request identifiers.
- Strict field validation.
- Missing and unexpected fields.
- Oversized ASCII and UTF-8 resume inputs.
- Maximum permitted resume size.
- Individual and combined skill-list limits.
- Startup model initialization.
- Model reuse without request-time refitting.

Run the API integration tests:

```bash
python -m pytest tests/test_api.py -v --tb=short
```

Run the complete project test suite:

```bash
python -m pytest -v --tb=short
```

### Verified Test Results

| Test suite | Passed | Failed |
|------------|--------|--------|
| Synthetic data generation | 5 | 0 |
| Skill normalization | 35 | 0 |
| Hybrid matching | 35 | 0 |
| FastAPI integration | 28 | 0 |
| Total | 103 | 0 |

The API integration suite completed in 6.68 seconds.

The complete regression suite completed in 7.40 seconds.

One non-blocking Starlette/AnyIO dependency deprecation
warning was reported.

## 13. Model Version and Training Data

The API uses model version `hybrid-v1.1.0`.

The TF-IDF vectorizer is fitted using 37 synthetic
job documents created before May 1, 2026.

Training documents contain job titles and technical
skill requirements. The golden evaluation dataset
is not used to fit the vectorizer.

The previous hybrid matcher remains available for
backward compatibility with existing project tests.

## 14. Performance Observations

| Observation | Result |
|-------------|--------|
| Swagger matching request | 1.635 ms |
| Live cURL matching request | 4.16 ms |
| API integration tests | 28 passed |
| Complete regression tests | 103 passed |

These measurements were collected during local
development. They are individual observations rather
than production load-testing results.

The endpoint latency excludes network transfer and
request validation overhead.

## 15. Limitations and Future Improvements

The current service uses TF-IDF lexical similarity
rather than a contextual embedding model. Its vocabulary
is limited by the synthetic training corpus.

The request schema does not include required job
experience. Therefore, the experience component
currently provides neutral full credit instead of
evaluating an experience gap.

Job skill inputs are trimmed and lowercased but are
expected to use canonical skill names. Full alias
resolution for job requirements remains a future
improvement.

Additional improvements include:

- Concurrent request and latency percentile testing.
- Independent evaluation of the updated model.
- Contextual semantic embeddings.
- Required job experience validation.
- Structured application logging.
- Authentication and rate limiting.
- Privacy-conscious validation error responses.
- Deployment and production monitoring.

The previous ranking benchmark should not be treated
as an evaluation of the updated startup-fitted model.

## 16. Conclusion

The FastAPI service provides a reproducible interface
for the existing resume matching pipeline.

Strict input validation, reusable model initialization,
explainable skill attribution, and automated testing
support reliable local operation.

All 103 project tests passed, and both live API
endpoints were successfully verified.