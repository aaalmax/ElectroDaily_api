from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from src.pl.api import api_router
from src.dal.database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Electronic Schedule API",
    description="API для управління електронним розкладом з багатошаровою архітектурою",
    version="1.0.0"
)

app.include_router(api_router, prefix="/api/v1")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()}
    )


@app.get("/")
def root():
    return {"message": "Electronic Schedule API"}
