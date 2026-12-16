from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlmodel import Field, SQLModel, col, delete, select

from database import SessionDep
from users import UserTable, get_current_user

router = APIRouter(prefix="/book", tags=["Book"])


class BookTable(SQLModel, table=True):
    page_id: int | None = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    title: str
    body: str
    date: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        index=True,
    )


class BookCreate(BaseModel):
    title: str
    body: str


class BookResponse(BaseModel):
    page_id: int
    user_id: str
    title: str
    body: str
    date: datetime


class PageID(BaseModel):
    page_id: int


@router.post("/post", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def post_page(
    session: SessionDep,
    current_user: Annotated[UserTable, Depends(get_current_user)],
    page: BookCreate,
):
    new_page = BookTable(
        user_id=str(current_user.id),
        title=page.title,
        body=page.body,
    )
    session.add(new_page)
    session.commit()
    session.refresh(new_page)
    return new_page


@router.get("/all/", response_model=list[BookResponse])
async def get_pages(
    session: SessionDep,
    current_user: Annotated[UserTable, Depends(get_current_user)],
):
    stmt = (
        select(BookTable)
        .where(BookTable.user_id == str(current_user.id))
        .order_by(col(BookTable.date).desc())
    )
    return session.exec(stmt).all()


@router.delete("/delete/all", status_code=status.HTTP_200_OK)
async def delete_all_pages(
    session: SessionDep,
    current_user: Annotated[UserTable, Depends(get_current_user)],
):
    stmt = delete(BookTable).where(BookTable.user_id == str(current_user.id))
    result = session.exec(stmt)
    session.commit()
    return {"deleted": result.rowcount or 0}


@router.delete("/delete", status_code=status.HTTP_200_OK)
async def delete_page(
    session: SessionDep,
    current_user: Annotated[UserTable, Depends(get_current_user)],
    page: PageID,
):
    stmt = select(BookTable).where(
        BookTable.page_id == page.page_id,
        BookTable.user_id == str(current_user.id),
    )
    db_page = session.exec(stmt).first()
    if not db_page:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Página no encontrada",
        )
    session.delete(db_page)
    session.commit()
    return {"deleted_page_id": page.page_id}