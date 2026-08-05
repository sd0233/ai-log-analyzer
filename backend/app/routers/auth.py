from fastapi import APIRouter, HTTPException

from app.schemas import LoginRequest, LoginResponse
from app.auth import create_token, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest):
    if not verify_password(payload.password):
        raise HTTPException(401, "Incorrect password")
    return LoginResponse(token=create_token())
