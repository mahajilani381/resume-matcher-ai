
# Resume Matcher AI

An AI-based resume and job matching project developed as
part of the Applied AI & Machine Learning Virtual Internship
on Placement.pk.

## Project Overview

Resume Matcher AI aims to match candidate profiles with
relevant job opportunities using skill normalization,
machine learning, and responsible AI practices.

## Week 1: Repository Bootstrap

The first milestone establishes a reproducible Python
development environment and a synthetic recruitment dataset.

### Features

- Deterministic dataset generation using seed 42.
- Realistic synthetic candidate and job profiles.
- Mixed-case skills, aliases, and inconsistent formatting.
- Fresh graduate and experienced candidate profiles.
- Six months of recruitment timestamps.
- Automated dataset validation and reproducibility tests.
- No paid APIs or external credentials required.

## Technology Stack

- Python 3.12.10
- FastAPI
- Pydantic
- scikit-learn
- pytest
- Git and GitHub

## Repository Structure

    resume-matcher-ai/
    ├── src/matcher/
    │   ├── __init__.py
    │   ├── data_gen.py
    │   ├── taxonomy/
    │   ├── ranking/
    │   ├── safety/
    │   └── api/
    ├── tests/
    │   └── test_data_gen.py
    ├── data/synthetic/
    ├── requirements.txt
    ├── .env.example
    ├── .gitignore
    └── README.md

## Local Setup

### Step 1: Create a virtual environment

From the repository root:

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate on Linux or macOS:

```bash
source .venv/bin/activate
```

### Step 2: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 3: Generate the dataset and run tests

```bash
python src/matcher/data_gen.py
python -m pytest -v
```

## Synthetic Dataset

| File | Records |
|---|---:|
| candidates.jsonl | 300 |
| jobs.jsonl | 60 |
| outcomes.jsonl | 1200 |
| Total | 1560 |

All generated records are synthetic and do not contain
real candidate personal information.

The dataset covers January to June 2026.

## Reproducibility

The generator uses a fixed random seed of 42,
consistent JSON serialization, and UTF-8 encoding.

Two runs using the same seed produce byte-identical
JSONL outputs in the tested environment.

## Automated Testing

The test suite validates:

- Deterministic reproducibility
- Expected dataset counts
- Valid candidate and job references
- Binary shortlisting values
- Valid recruitment timestamps

Local test result: 5 out of 5 tests passed.

## Development Roadmap

- [x] Week 1: Repository setup and synthetic dataset
- [ ] Week 2: Skill normalization and taxonomy
- [ ] Week 3: Hybrid matching engine and API
- [ ] Week 4: Fairness and AI safety
- [ ] Week 5: Quality testing

## Author

Maha Jilani

Electrical Engineering Student

Applied AI & Machine Learning Virtual Internship
