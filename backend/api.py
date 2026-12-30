from datetime import datetime
from decimal import Decimal

from bson import ObjectId
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.repair.repair_pipeline import RepairPipeline


app = FastAPI(
    title="BD-48 Text-to-MQL API",
    description="Schema-Sampling and Execution-Repair Text-to-MQL Generator",
    version="1.0.0",
)


class QueryRequest(BaseModel):
    question: str = Field(min_length=1)
    database_id: str = Field(min_length=1)


pipeline = RepairPipeline()


def json_safe(value):
    if isinstance(value, ObjectId):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, dict):
        return {str(key): json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [json_safe(item) for item in value]
    return value


@app.get("/")
def home():
    return {
        "project": "BD-48 Text-to-MQL Generator",
        "status": "running",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/generate")
def generate_query(request: QueryRequest):
    try:
        result = pipeline.run(
            question=request.question,
            database_id=request.database_id,
            max_retries=2,
        )

        return {
            "success": result["success"],
            "question": request.question,
            "database_id": request.database_id,
            "mql": result.get("mql"),
            "results": json_safe(result.get("results", [])),
            "attempts": result.get("attempts", 0),
            "history": result.get("history", []),
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


@app.on_event("shutdown")
def shutdown():
    pipeline.close()
