from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status,Response
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlmodel import Field, SQLModel, select
from database import SessionDep
from secOps import PW, TOKEN
import jwt
import uuid


router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login")
# Annotated[str, Depends(oauth2_scheme)]


class UserBase(SQLModel):
    name: str = Field(index=True)
    power: str = Field(default="USER")


class UserTable(UserBase, table=True):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    password_hash: str


class UserCreate(UserBase):
    password: str

class UserPublic(UserBase):
    pass

class ResponseLogin(BaseModel):
    access_token:str

class UserLogin(BaseModel):
    name: str
    password: str

class UserDelete(BaseModel):
    token_required:str



@router.post("/users/create", status_code=status.HTTP_201_CREATED)
async def create(user_in: UserCreate, session: SessionDep):
    existing_user = session.exec(
        select(UserTable).where(UserTable.name == user_in.name)
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with the same name already exists",
        )

    db_user = UserTable(
        name=user_in.name,
        power=user_in.power or "USER",
        password_hash=PW.createPw(user_in.password) if hasattr(PW, "createPw") else user_in.password,
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return Response(status_code=status.HTTP_200_OK)


@router.post("/users/login", response_model=ResponseLogin, status_code=status.HTTP_200_OK)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: SessionDep,
):
    user = session.exec(
        select(UserTable).where(UserTable.name == form_data.username)
    ).first()

    if not user or not PW.checkPw(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect username or password",
        )

    access_token = TOKEN.create((user.name, user.power))
    return {"access_token": access_token}

async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    session: SessionDep,
) -> UserTable:
    try:
        payload = TOKEN.decrypt(token)
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    username = payload.get("name")
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = session.exec(
        select(UserTable).where(UserTable.name == username)
    ).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user

@router.delete("/me/delete", status_code=status.HTTP_204_NO_CONTENT)
async def delete_my_account(
    session: SessionDep,
    current_user: Annotated[UserTable, Depends(get_current_user)],
):
    session.delete(current_user)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
#all tested