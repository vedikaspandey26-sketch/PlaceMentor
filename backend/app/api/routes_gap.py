from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db import schemas
from app.services.gap_service import compute_gap, get_gap_for_user

router = APIRouter(prefix="/api/gap", tags=["gap"])


@router.post("/compute", response_model=schemas.GapResponse)
def recompute_gap(payload: schemas.GapComputeRequest, db: Session = Depends(get_db)):
    try:
        return compute_gap(db, payload.user_id, payload.company_ids or None)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e


@router.get("/{user_id}", response_model=schemas.GapResponse)
def get_gap(user_id: int, db: Session = Depends(get_db)):
    result = get_gap_for_user(db, user_id)
    if not result:
        raise HTTPException(status_code=404, detail="No skill gap data found")
    return result
