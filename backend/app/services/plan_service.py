from datetime import datetime
from sqlalchemy.orm import Session
from app.db import models


def get_plan_for_user(db: Session, user_id: int) -> models.Plan | None:
    return (
        db.query(models.Plan)
        .filter(models.Plan.user_id == user_id)
        .order_by(models.Plan.created_at.desc())
        .first()
    )


def toggle_task(db: Session, task_id: int, is_done: bool) -> models.Task | None:
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        return None
    task.is_done = is_done
    task.completed_at = datetime.utcnow() if is_done else None
    db.add(task)
    db.commit()
    db.refresh(task)
    return task
