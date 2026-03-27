import logging

from fastapi import APIRouter, HTTPException

from app.database import supabase
from app.models.schemas import AuthRequest, LoginResponse, SignupResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/signup", response_model=SignupResponse, summary="Register a new user")
async def signup(body: AuthRequest):
    try:
        res = supabase.auth.sign_up({"email": body.email, "password": body.password})
        return SignupResponse(
            message="Signup successful. Check your email to confirm.",
            user_id=res.user.id,
        )
    except Exception as e:
        logger.warning("Signup failed for %s: %s", body.email, e)
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login", response_model=LoginResponse, summary="Login and get access token")
async def login(body: AuthRequest):
    try:
        res = supabase.auth.sign_in_with_password(
            {"email": body.email, "password": body.password}
        )
        return LoginResponse(
            access_token=res.session.access_token,
            token_type="bearer",
            user_id=res.user.id,
        )
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
