from sqlalchemy.orm.session import Session


from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.core.config import settings

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker[Session](autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = (
        SessionLocal()
    )  # This is a session factory. This creates a new session for each request.
    try:
        yield db  # This yields the session for the request.
    finally:
        db.close()  # This closes the session after the request is complete.
