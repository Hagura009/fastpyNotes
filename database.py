from sqlmodel import SQLModel, create_engine , Session
from fastapi import Depends
from typing import Annotated

sqlite_file_name = "mi_base.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)

async def get_session():
    with Session(engine) as session:
        yield session


SessionDep= Annotated[Session, Depends(get_session)]

def create_db_and_tables() -> None:

    from book import BookTable
    from users import UserBase
    SQLModel.metadata.create_all(engine)
