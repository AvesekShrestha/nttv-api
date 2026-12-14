from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from ticket.api.rest_api import router

from ticket.api.rest_api.v1.middlewares.exception_handler_middleware import ErrorHandlerMiddleware
from ticket.api.rest_api.v1.middlewares.jwt_authentication_middleware import JWTAuthenticationMiddleware

from ticket.config.container import container

app = FastAPI()

# Static file storage
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app.mount(
    "/static/uploads",
    StaticFiles(directory=UPLOAD_DIR),
    name="uploads",
)

# API routes
app.include_router(router, prefix="/api")

# Middlewares
app.add_middleware(
    JWTAuthenticationMiddleware,
    jwt_generator=container.jwt_generator()
)

app.add_middleware(ErrorHandlerMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
