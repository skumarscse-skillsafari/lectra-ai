from fastapi import FastAPI, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from evaluation_engine import EvaluationEngine
from database import save_evaluation, get_evaluation, get_all_evaluations
import os
import aiofiles
import uuid
from typing import Optional

app = FastAPI(title="Faculty Evaluation API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize evaluation engine
evaluation_engine = EvaluationEngine()

# Create uploads directory
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.get("/")
def root():
    return {"status": "Backend running", "version": "1.0.0"}

@app.post("/upload")
async def upload_demo(
    name: str = Form(...),
    subject: str = Form(...),
    level: str = Form(...),
    experience: int = Form(...),
    file: UploadFile = Form(...)
):
    """Upload and evaluate teaching demo"""
    try:
        # Determine file type
        content_type = file.content_type or ""
        if "video" in content_type:
            file_type = "video"
            file_ext = ".mp4"
        elif "audio" in content_type:
            file_type = "audio"
            file_ext = ".mp3"
        else:
            # Try to infer from filename
            filename_lower = file.filename.lower()
            if any(ext in filename_lower for ext in [".mp4", ".webm", ".avi", ".mov"]):
                file_type = "video"
                file_ext = ".mp4"
            elif any(ext in filename_lower for ext in [".mp3", ".wav", ".m4a"]):
                file_type = "audio"
                file_ext = ".mp3"
            else:
                raise HTTPException(status_code=400, detail="Unsupported file type")
        
        # Save uploaded file
        file_id = str(uuid.uuid4())
        file_path = os.path.join(UPLOAD_DIR, f"{file_id}{file_ext}")
        
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Run evaluation
        evaluation_result = evaluation_engine.evaluate(
            file_path=file_path,
            file_type=file_type,
            name=name,
            subject=subject,
            level=level,
            experience=experience
        )
        
        if "error" in evaluation_result:
            raise HTTPException(status_code=500, detail=evaluation_result["error"])
        
        # Save to database
        evaluation_result["file_id"] = file_id
        evaluation_result["file_path"] = file_path
        evaluation_id = save_evaluation(evaluation_result)
        evaluation_result["evaluation_id"] = evaluation_id

        # PyMongo may add an ObjectId `_id` field to the dict; remove it from the API response
        evaluation_result.pop("_id", None)

        # Ensure all values (e.g., datetimes, ObjectIds) are JSON serializable
        safe_result = jsonable_encoder(evaluation_result)

        # Return result
        return JSONResponse(content=safe_result)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {str(e)}")

@app.get("/evaluations")
async def get_evaluations():
    """Get all evaluations"""
    try:
        evaluations = get_all_evaluations()
        # Remove file_path from response for security
        for eval in evaluations:
            eval.pop("file_path", None)
        return {"evaluations": evaluations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/evaluations/{evaluation_id}")
async def get_evaluation_by_id(evaluation_id: str):
    """Get specific evaluation by ID"""
    try:
        evaluation = get_evaluation(evaluation_id)
        if not evaluation:
            raise HTTPException(status_code=404, detail="Evaluation not found")
        evaluation.pop("file_path", None)
        return evaluation
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
