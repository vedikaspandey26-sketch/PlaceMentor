from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db import schemas
from app.services.plan_service import get_plan_for_user, toggle_task

router = APIRouter(prefix="/api/plan", tags=["plan"])


@router.get("/{user_id}", response_model=schemas.PlanOut)
def get_plan(user_id: int, db: Session = Depends(get_db)):
    plan = get_plan_for_user(db, user_id)
    if not plan:
        raise HTTPException(status_code=404, detail="No plan found for user")
    return plan


@router.post("/task/{task_id}/toggle", response_model=schemas.TaskOut)
def toggle_task_status(task_id: int, payload: schemas.TaskToggle, db: Session = Depends(get_db)):
    task = toggle_task(db, task_id, payload.is_done)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
