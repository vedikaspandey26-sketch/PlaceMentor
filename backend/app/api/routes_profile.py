from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db import schemas
from app.services.profile_service import (
    parse_resume,
    fetch_github_profile,
    fetch_leetcode_profile,
    fetch_codeforces_profile,
    merge_profile,
)

router = APIRouter(prefix="/api/profile", tags=["profile"])


@router.post("/upload-resume", response_model=schemas.ResumeExtract)
async def upload_resume(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 5MB)")
    return await parse_resume(filename=file.filename, content=content)


@router.get("/github/{username}", response_model=schemas.GitHubProfile)
async def get_github(username: str):
    return await fetch_github_profile(username)


@router.get("/leetcode/{handle}", response_model=schemas.LeetCodeProfile)
async def get_leetcode(handle: str):
    return await fetch_leetcode_profile(handle)


@router.get("/codeforces/{handle}", response_model=schemas.CodeforcesProfile)
async def get_codeforces(handle: str):
    return await fetch_codeforces_profile(handle)


@router.post("/", response_model=schemas.UserOut)
def save_profile(payload: schemas.ProfileMerge, db: Session = Depends(get_db)):
    user = merge_profile(db, payload)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
