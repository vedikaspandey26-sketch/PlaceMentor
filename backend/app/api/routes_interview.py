from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import schemas
from app.db.database import get_db
from app.services.interview_service import (
    end_interview,
    list_interviews,
    start_interview,
    submit_answer,
)

router = APIRouter(prefix="/api/interview", tags=["interview"])


@router.post("/start", response_model=schemas.InterviewOut)
def start_mock_interview(payload: schemas.InterviewStart, db: Session = Depends(get_db)):
    try:
        return start_interview(db, payload.user_id, payload.type)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e


@router.post("/answer", response_model=schemas.InterviewOut)
def answer_mock_interview(payload: schemas.InterviewAnswer, db: Session = Depends(get_db)):
    if not payload.answer.strip():
        raise HTTPException(status_code=400, detail="Answer cannot be empty")
    try:
        return submit_answer(db, payload.interview_id, payload.answer)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.post("/end", response_model=schemas.InterviewOut)
def end_mock_interview(payload: schemas.InterviewEnd, db: Session = Depends(get_db)):
    try:
        return end_interview(db, payload.interview_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e


@router.get("/{user_id}", response_model=list[schemas.InterviewOut])
def get_user_interviews(user_id: int, db: Session = Depends(get_db)):
    return list_interviews(db, user_id)
