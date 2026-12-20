from fastapi import FastAPI

from app.core.config import settings
from app.db.session import Base, engine
from app.modules.auth.controller import router as auth_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME, version="1.0.0")
app.include_router(auth_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
