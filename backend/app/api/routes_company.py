from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db import models, schemas
from app.services import company_service

router = APIRouter(prefix="/api", tags=["company"])


@router.get("/companies", response_model=list[schemas.CompanyOut])
def list_companies(db: Session = Depends(get_db)):
    companies = db.query(models.Company).order_by(models.Company.id).all()
    return [
        company_service.serialize_company(c, company_service.count_chunks_for_company(c.id))
        for c in companies
    ]


@router.post("/company/add-custom", response_model=schemas.CompanyOut)
def add_custom_company(payload: schemas.CompanyCreate, db: Session = Depends(get_db)):
    if not payload.name.strip() or not payload.description.strip():
        raise HTTPException(status_code=400, detail="Company name and job description are required")
    try:
        company, chunks = company_service.add_company(db, payload, is_custom=True)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not store custom company JD: {e}") from e
    return company_service.serialize_company(company, chunks)
