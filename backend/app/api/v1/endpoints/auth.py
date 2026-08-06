# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends, HTTPException, status  # type: ignore
# pyrefly: ignore [missing-import]
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm  # type: ignore
# pyrefly: ignore [missing-import]
from sqlalchemy.ext.asyncio import AsyncSession  # type: ignore
# pyrefly: ignore [missing-import]
from sqlalchemy import select  # type: ignore

from app.core.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token
from app.db.models.user import User
from app.schemas.auth import UserCreate, UserResponse, Token, UserLogin
# pyrefly: ignore [missing-import]
from jose import JWTError, jwt  # type: ignore
from app.core.config import settings

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login", auto_error=False)

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()
    if user is None:
        raise credentials_exception
    return user

async def get_optional_current_user(
    token: str | None = Depends(oauth2_scheme_optional),
    db: AsyncSession = Depends(get_db)
) -> User:
    if token:
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            user_id: str = payload.get("sub")
            if user_id:
                result = await db.execute(select(User).where(User.id == user_id))
                user = result.scalars().first()
                if user:
                    return user
        except Exception:
            pass

    # Default Guest User for anonymous mobile/web uploads
    result = await db.execute(select(User).where(User.email == "guest@momentintelligence.ai"))
    demo_user = result.scalars().first()
    if not demo_user:
        demo_user = User(
            email="guest@momentintelligence.ai",
            full_name="Guest User",
            hashed_password=get_password_hash("guestpass123")
        )
        db.add(demo_user)
        await db.commit()
        await db.refresh(demo_user)
    return demo_user

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == user_in.email))
    existing_user = result.scalars().first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User with this email already exists.")

    new_user = User(
        email=user_in.email,
        full_name=user_in.full_name,
        hashed_password=get_password_hash(user_in.password)
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

# pyrefly: ignore [missing-import]
from fastapi import Request

@router.post("/login", response_model=Token)
async def login(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    content_type = request.headers.get("content-type", "")
    username = ""
    password = ""

    if "application/json" in content_type:
        data = await request.json()
        username = data.get("username") or data.get("email", "")
        password = data.get("password", "")
    else:
        form = await request.form()
        username = form.get("username") or form.get("email", "")
        password = form.get("password", "")

    result = await db.execute(select(User).where(User.email == username))
    user = result.scalars().first()
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    access_token = create_access_token(subject=user.id)
    return Token(access_token=access_token, token_type="bearer", user=UserResponse.model_validate(user))

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user
