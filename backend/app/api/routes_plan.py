from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import schemas
from app.db.database import get_db
from app.services.plan_service import (
    generate_plan_for_user,
    get_plan_for_user,
    serialize_plan,
    submit_quiz,
    toggle_task,
    verify_plan_for_user,
)

router = APIRouter(prefix="/api/plan", tags=["plan"])
quiz_router = APIRouter(prefix="/api/quiz", tags=["quiz"])


@router.get("/{user_id}", response_model=schemas.PlanOut)
def get_plan(user_id: int, db: Session = Depends(get_db)):
    plan = get_plan_for_user(db, user_id)
    if not plan:
        raise HTTPException(status_code=404, detail="No plan found for user")
    return serialize_plan(db, plan)


@router.post("/generate", response_model=schemas.PlanOut)
def generate_plan(payload: schemas.PlanGenerateRequest, db: Session = Depends(get_db)):
    try:
        return generate_plan_for_user(db, payload.user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e


@router.post("/verify", response_model=schemas.PlanVerifyResponse)
def verify_plan(payload: schemas.PlanVerifyRequest, db: Session = Depends(get_db)):
    try:
        return verify_plan_for_user(db, payload.user_id, payload.plan_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e


@router.post("/task/{task_id}/toggle", response_model=schemas.TaskOut)
def toggle_task_status(task_id: int, payload: schemas.TaskToggle, db: Session = Depends(get_db)):
    task = toggle_task(db, task_id, payload.is_done)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@quiz_router.post("/submit", response_model=schemas.QuizSubmitResponse)
def submit_quiz_attempt(payload: schemas.QuizSubmitRequest, db: Session = Depends(get_db)):
    try:
        return submit_quiz(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
