import logging
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from app.schemas import RequirementRequest, ReviewRequest
from app.services.document_parser import extract_resume_text
from app.services.evaluator import extract_requirements, evaluate_resume


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="ResumePilot AI Backend",
    description="Educational resume evaluation API",
    version="1.0.0",
)

evaluations_store = {}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024


@app.get("/")
def home():
    return {
        "message": "Welcome to ResumePilot AI Backend",
        "version": "1.0.0",
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "ResumePilot AI Backend",
    }


@app.post("/resumes/upload")
async def upload_resume(file: UploadFile = File(...)):
    logger.info("Resume upload received: %s", file.filename)
    file_bytes = await file.read(MAX_UPLOAD_BYTES + 1)

    try:
        resume_text = extract_resume_text(file.filename or "", file_bytes)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        logger.exception("Resume extraction failed")
        raise HTTPException(
            status_code=400,
            detail="Could not read the uploaded document",
        )

    logger.info("Resume text extracted successfully")
    return {
        "filename": file.filename,
        "character_count": len(resume_text),
        "extracted_text": resume_text,
    }


@app.post("/requirements/extract")
def requirements_endpoint(request: RequirementRequest):
    requirements = extract_requirements(request.job_description)
    return {
        "requirement_count": len(requirements),
        "requirements": requirements,
    }


@app.post("/evaluations")
async def create_evaluation(
    file: UploadFile = File(...),
    job_description: str = Form(...),
):
    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty",
        )

    file_bytes = await file.read(MAX_UPLOAD_BYTES + 1)

    try:
        resume_text = extract_resume_text(file.filename or "", file_bytes)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        logger.exception("Resume extraction failed during evaluation")
        raise HTTPException(
            status_code=400,
            detail="Could not read the uploaded resume",
        )

    results = evaluate_resume(resume_text, job_description)
    evaluation_id = str(uuid4())
    counts = {
        "SUPPORTED": 0,
        "PARTIALLY_SUPPORTED": 0,
        "NOT_VERIFIED": 0,
        "NOT_FOUND": 0,
    }

    for result in results:
        counts[result["status"]] += 1
        result["human_review"] = {
            "decision": "pending",
            "reviewer_note": "",
        }

    evaluation = {
        "evaluation_id": evaluation_id,
        "filename": file.filename,
        "requirement_count": len(results),
        "status_summary": counts,
        "requirements": results,
    }
    evaluations_store[evaluation_id] = evaluation
    logger.info("Evaluation %s completed", evaluation_id)
    return evaluation


@app.get("/evaluations/{evaluation_id}")
def get_evaluation(evaluation_id: str):
    evaluation = evaluations_store.get(evaluation_id)
    if evaluation is None:
        raise HTTPException(status_code=404, detail="Evaluation not found")
    return evaluation


@app.patch("/evaluations/{evaluation_id}/review")
def review_evaluation(evaluation_id: str, request: ReviewRequest):
    evaluation = evaluations_store.get(evaluation_id)
    if evaluation is None:
        raise HTTPException(status_code=404, detail="Evaluation not found")

    index = request.requirement_index
    if index >= len(evaluation["requirements"]):
        raise HTTPException(status_code=404, detail="Requirement not found")

    requirement = evaluation["requirements"][index]
    requirement["human_review"] = {
        "decision": request.decision,
        "reviewer_note": request.reviewer_note,
    }
    logger.info("Human review recorded for evaluation %s", evaluation_id)
    return {
        "message": "Human review saved",
        "evaluation_id": evaluation_id,
        "requirement_index": index,
        "human_review": requirement["human_review"],
    }