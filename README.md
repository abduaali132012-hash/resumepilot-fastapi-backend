# ResumePilot AI Backend

A Python FastAPI backend for resume evaluation and job requirement analysis. It extracts text from resumes, identifies job requirements, matches resume evidence against those requirements, and supports human review of evaluation results.

## Features

- **Resume Upload:** Accepts PDF, DOCX, and TXT resume files.
- **Document Parsing:** Extracts readable text from uploaded resumes.
- **Job Requirement Extraction:** Identifies individual requirements from job descriptions.
- **Resume Evaluation:** Compares resume content with job requirements using keyword matching.
- **Evidence Matching:** Returns matching resume sentences and matched terms.
- **Confidence Scores:** Calculates a keyword-overlap score for each requirement.
- **Human Review:** Allows reviewers to accept, reject, or request further review.
- **API Validation:** Uses Pydantic models to validate incoming requests.
- **Health Check:** Provides an endpoint to check API availability.
- **Automated Testing:** Includes eight API tests using pytest.

## Technology Stack

- Python 3.12
- FastAPI
- Pydantic
- Uvicorn
- pytest
- HTTPX
- pypdf
- python-docx
- python-multipart

## Project Structure

```text
resumepilot-fastapi-backend/
│
├── app/
│   ├── services/
│   │   ├── document_parser.py
│   │   ├── evaluator.py
│   │   └── __init__.py
│   │
│   ├── main.py
│   ├── schemas.py
│   └── __init__.py
│
├── tests/
│   └── test_api.py
│
├── .gitignore
└── requirements.txt
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/abduaali132012-hash/resumepilot-fastapi-backend.git
```

### 2. Navigate to the project directory

```bash
cd resumepilot-fastapi-backend
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

## Run the Application

Start the FastAPI development server:

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### Interactive API Documentation

FastAPI automatically generates interactive API documentation.

Open:

```text
http://127.0.0.1:8000/docs
```

Alternative documentation:

```text
http://127.0.0.1:8000/redoc
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Health check |
| POST | `/resumes/upload` | Upload and extract resume text |
| POST | `/requirements/extract` | Extract job requirements |
| POST | `/evaluations` | Create a resume evaluation |
| GET | `/evaluations/{evaluation_id}` | Retrieve an evaluation |
| PATCH | `/evaluations/{evaluation_id}/review` | Submit a human review |

### Resume Evaluation Statuses

Each job requirement receives one of four statuses:

- `SUPPORTED` — Strong keyword overlap was found.
- `PARTIALLY_SUPPORTED` — Some relevant terms were found.
- `NOT_VERIFIED` — Limited matching evidence was found.
- `NOT_FOUND` — No matching terms were found.

The confidence score represents keyword overlap, not proof that a candidate possesses a particular skill. Human verification remains important.

### Human Review Decisions

Reviewers can submit one of these decisions:

- `accepted`
- `rejected`
- `needs_review`

## File Upload Restrictions

Supported formats:

- PDF
- DOCX
- TXT

Maximum file size: **5 MB**.

Empty files, unsupported formats, oversized files, and documents without readable text are rejected.

## Running Tests

Run the automated test suite:

```bash
python -m pytest -q
```

The current test suite contains eight tests covering API health, document uploads, requirement extraction, evaluation creation, evaluation retrieval, human review, and error handling.

## Current Implementation Notes

- Evaluation results are currently stored in an in-memory Python dictionary.
- Evaluation records are not persistent and are lost when the application restarts.
- SQLite database integration has not yet been implemented.
- Resume evaluation currently uses rule-based keyword matching rather than an external AI or LLM service.
- This is an educational development project and is not yet a production-ready hiring or recruitment system.

## Future Improvements

- SQLite database integration for persistent evaluation records.
- More advanced resume and job-description matching.
- AI-powered evaluation and analysis.
- Authentication and authorization.
- Improved API security and file validation.
- Additional automated tests.
- Deployment to a cloud hosting platform.

## Author

**Abdu Ali Adem**

Python Backend Developer | FastAPI | REST APIs | AI Applications

GitHub: [@abduaali132012-hash](https://github.com/abduaali132012-hash)

---

*Built as a practical backend development project to explore REST API development, document processing, automated testing, and resume evaluation.*