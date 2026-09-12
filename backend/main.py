from fastapi import FastAPI

from .database import engine, Base
from . import models
from. routes.auth import router as auth_router
from .routes.books import router as books_router
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from fastapi.responses import FileResponse
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler

limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="BookNest API",
    description="Backend API for BookNest",
    version="1.0.0"
)


app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)

frontend_path = (
    Path(__file__).resolve().parent.parent / "frontend"
)

covers_path = (
    Path(__file__).resolve().parent
    / "data"
    / "covers"
)

books_path = (
    Path(__file__).resolve().parent
    / "data"
    / "books"
)


#static files
app.mount(
    "/frontend",
    StaticFiles(directory=frontend_path),
    name="frontend"
)

app.mount(
    "/frontend-covers",
    StaticFiles(directory=str(covers_path)),
    name="frontend-covers"
)

app.mount(
    "/frontend-books",
    StaticFiles(directory=str(books_path)),
    name="frontend-books"
)

# routers
app.include_router(auth_router)
app.include_router(books_router)

#database
Base.metadata.create_all(bind=engine)




    
@app.get("/")
def landing_page():
    frontend_path = Path(__file__).resolve().parent.parent / "frontend"

    return FileResponse(frontend_path / "landing.html")


@app.get("/login.html")
def login_page():
    frontend_path = Path(__file__).resolve().parent.parent / "frontend"

    return FileResponse(
        frontend_path / "login.html"
    )

@app.get("/register.html")
def register_page():
    frontend_path = Path(__file__).resolve().parent.parent / "frontend"

    return FileResponse(
        frontend_path / "register.html"
    )

@app.get("/library.html")
def library_page():
    return FileResponse(
        frontend_path / "library.html"
    )

@app.get("/book.html")
def book_page():
    return FileResponse(
        frontend_path / "book.html"
    )

@app.get("/account.html")
def account_page():
    return FileResponse(
        frontend_path / "account.html"
    )

@app.get("/api/health")
def health_check():
    return {
        "status": "ok"
    }