from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.db import models, schemas
from app.db.database import get_db
from app.services import chat_service, plan_service, report_service
from app.tools.calendar_tool import calendar_integration_status, export_plan_ics
from app.tools.gmail_tool import format_weekly_report_email

router = APIRouter(prefix="/api/report", tags=["report"])
chat_router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.get("/{user_id}", response_model=schemas.ReportOut)
def get_weekly_report(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    report = report_service.get_latest_report(db, user_id)
    if not report:
        report = report_service.generate_weekly_report(db, user_id)
    return report


@router.post("/weekly/{user_id}", response_model=schemas.ReportOut)
def generate_weekly_report(user_id: int, db: Session = Depends(get_db)):
    try:
        return report_service.generate_weekly_report(db, user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e


@router.get("/{user_id}/calendar.ics")
def download_plan_ics(user_id: int, db: Session = Depends(get_db)):
    plan = plan_service.get_plan_for_user(db, user_id)
    if not plan:
        raise HTTPException(status_code=404, detail="No active 7-day plan found for user")
    tasks = (
        db.query(models.Task)
        .filter(models.Task.plan_id == plan.id)
        .order_by(models.Task.day.asc(), models.Task.id.asc())
        .all()
    )
    ics_content = export_plan_ics(plan, tasks)
    return Response(
        content=ics_content,
        media_type="text/calendar",
        headers={"Content-Disposition": f'attachment; filename="placementor-plan-{plan.id}.ics"'},
    )


@router.get("/{user_id}/calendar-status")
def get_calendar_status(user_id: int):
    return calendar_integration_status()


@router.post("/{user_id}/email-preview", response_model=schemas.EmailPreviewOut)
def preview_weekly_email(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    report = report_service.get_latest_report(db, user_id)
    if not report:
        report = report_service.generate_weekly_report(db, user_id)
    return format_weekly_report_email(user, report)


@chat_router.post("", response_model=schemas.ChatResponse)
@chat_router.post("/", response_model=schemas.ChatResponse)
def post_chat(payload: schemas.ChatMessage, db: Session = Depends(get_db)):
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    try:
        return chat_service.handle_chat_message(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
