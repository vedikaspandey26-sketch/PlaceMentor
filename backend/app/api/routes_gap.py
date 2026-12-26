from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db import schemas
from app.services.gap_service import get_gap_for_user

router = APIRouter(prefix="/api/gap", tags=["gap"])


@router.get("/{user_id}", response_model=schemas.GapResponse)
def get_gap(user_id: int, db: Session = Depends(get_db)):
    result = get_gap_for_user(db, user_id)
    if not result:
        raise HTTPException(status_code=404, detail="No skill gap data found")
    return result
