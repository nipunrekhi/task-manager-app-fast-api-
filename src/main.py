from contextlib import asynccontextmanager


from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from sqlmodel import SQLModel

from api import auth, tasks
from core.config import settings
from db.session import engine
from dependencies.auth import validate_global_token
from exceptions.http_exception import http_exception_handler
from exceptions.validation_exception import validation_exception_handler
from middleware.request_logging_middleware import RequestLoggingMiddleware
from scheduler import start_scheduler, stop_scheduler


@asynccontextmanager
async def lifespan(_app: FastAPI):
    SQLModel.metadata.create_all(engine)
    start_scheduler()

    try:
        yield
    finally:
        stop_scheduler()


app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

global_router = APIRouter(prefix=settings.API_V1_STR)

protected_router = APIRouter(dependencies=[Depends(validate_global_token)])
protected_router.include_router(tasks.router)
global_router.include_router(protected_router)
global_router.include_router(auth.router)

app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)

app.include_router(global_router)


@app.get("/health", status_code=status.HTTP_200_OK)
def health():
    return {"message": "OK"}
