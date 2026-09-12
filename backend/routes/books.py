from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Request
from sqlalchemy.orm import Session
from pathlib import Path
from uuid import uuid4
from ..database import get_db
from ..models import Book, ReadingActivity
from ..schemas import BookCreate, BookUpdate, BookResponse
from ..security import get_current_admin, get_current_user
from slowapi import Limiter
from slowapi.util import get_remote_address


limiter = Limiter(key_func=get_remote_address)


router = APIRouter(
    prefix="/api/books",
    tags=["Books"]
)

# =========================
# Cover Upload Configuration
# =========================

COVERS_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "covers"
)

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp"
}

# =========================
# Book PDF Upload Configuration
# =========================

BOOKS_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "books"
)

ALLOWED_BOOK_TYPES = {
    "application/pdf": ".pdf"
}

# =========================
# Upload Book Cover
# =========================

@router.post(
    "/upload-cover"
)
async def upload_cover(
    file: UploadFile = File(...),
    admin_user=Depends(get_current_admin)
):
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported image type. "
                "Please upload a JPG, PNG, or WEBP image."
            )
        )

    COVERS_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    file_extension = ALLOWED_IMAGE_TYPES[
        file.content_type
    ]

    unique_filename = (
        f"{uuid4().hex}{file_extension}"
    )

    file_path = (
        COVERS_PATH / unique_filename
    )

    file_contents = await file.read()

    if not file_contents:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    with open(
        file_path,
        "wb"
    ) as saved_file:

        saved_file.write(
            file_contents
        )

    return {
        "message": "Cover uploaded successfully",
        "filename": unique_filename,
        "cover_image": (
            f"/frontend-covers/{unique_filename}"
        )
    }


# =========================
# Upload Actual Book PDF
# =========================

@router.post(
    "/upload-book"
)
async def upload_book_file(
    file: UploadFile = File(...),
    admin_user=Depends(get_current_admin)
):
    if file.content_type not in ALLOWED_BOOK_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported book file type. Please upload a PDF."
        )

    BOOKS_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    file_extension = ALLOWED_BOOK_TYPES[
        file.content_type
    ]

    unique_filename = (
        f"{uuid4().hex}{file_extension}"
    )

    file_path = (
        BOOKS_PATH / unique_filename
    )

    file_contents = await file.read()

    if not file_contents:
        raise HTTPException(
            status_code=400,
            detail="The uploaded book file is empty."
        )

    with open(
        file_path,
        "wb"
    ) as saved_file:

        saved_file.write(
            file_contents
        )

    return {
        "message": "Book uploaded successfully",
        "filename": unique_filename,
        "book_file": (
            f"/frontend-books/{unique_filename}"
        )
    }

@router.post(
    "",
    response_model=BookResponse,
    status_code=201
)
def create_book(
    book: BookCreate,
    db: Session = Depends(get_db),
    admin_user = Depends(get_current_admin)
):
    new_book = Book(
        title=book.title,
        author=book.author,
        description=book.description,
        category=book.category,
        cover_image=book.cover_image,
        published_year=book.published_year
    )

    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book


@router.get(
    "",
    response_model=list[BookResponse]
)
def get_books(
    search: str | None = None,
    category: str | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Book)

    if search:
        search_value = f"%{search}%"

        query = query.filter(
            (Book.title.ilike(search_value)) |
            (Book.author.ilike(search_value))
        )

    if category:
        query = query.filter(
            Book.category.ilike(category)
        )

    books = query.order_by(
        Book.id.desc()
    ).all()

    return books

# =========================
# Start Reading a Book
# =========================

@router.post(
    "/{book_id}/reading",
)
def start_reading(
    book_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user)
):
    book = db.query(Book).filter(
        Book.id == book_id
    ).first()

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    activity = db.query(ReadingActivity).filter(
        ReadingActivity.user_id == user_id,
        ReadingActivity.book_id == book_id
    ).first()

    if activity:
        return activity

    activity = ReadingActivity(
        user_id=user_id,
        book_id=book_id,
        progress=0,
        status="reading"
    )

    db.add(activity)
    db.commit()
    db.refresh(activity)

    return activity

# =========================
# Update Reading Progress
# =========================

@router.put(
    "/{book_id}/reading",
)
def update_reading(
    book_id: int,
    progress: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user)
):
    activity = db.query(ReadingActivity).filter(
        ReadingActivity.user_id == user_id,
        ReadingActivity.book_id == book_id
    ).first()

    if not activity:
        raise HTTPException(
            status_code=404,
            detail="Reading activity not found"
        )

    if progress < 0 or progress > 100:
        raise HTTPException(
            status_code=400,
            detail="Progress must be between 0 and 100"
        )

    activity.progress = progress

    if progress == 100:
        activity.status = "finished"
    elif progress > 0:
        activity.status = "reading"

    db.commit()
    db.refresh(activity)

    return activity

# =========================
# Get My Reading Activity
# =========================

@router.get(
    "/my-reading"
)
def get_my_reading(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user)
):
    activities = db.query(
        ReadingActivity
    ).filter(
        ReadingActivity.user_id == user_id
    ).all()

    return activities


@router.get(
    "/{book_id}",
    response_model=BookResponse
)
def get_book(
    book_id: int,
    db: Session = Depends(get_db)
):
    book = db.query(Book).filter(
        Book.id == book_id
    ).first()

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    return book


@router.put(
    "/{book_id}",
    response_model=BookResponse
)
def update_book(
    book_id: int,
    book_data: BookUpdate,
    db: Session = Depends(get_db),
    admin_user = Depends(get_current_admin)
):
    book = db.query(Book).filter(
        Book.id == book_id
    ).first()

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    update_data = book_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(book, field, value)

    db.commit()
    db.refresh(book)

    return book


@router.delete(
    "/{book_id}"
)
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    admin_user = Depends(get_current_admin)
):
    book = db.query(Book).filter(
        Book.id == book_id
    ).first()

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found"
        )

    db.delete(book)
    db.commit()

    return {
        "message": "Book deleted successfully"
    }

@router.post("/librarian")
@limiter.limit("30/minute")
def librarian(request: Request, message: str, user_id: int= Depends(get_current_user), db: Session = Depends(get_db)):

    message_lower = message.lower().strip()

        # Check the user's current reading
    if "currently reading" in message_lower or "what am i reading" in message_lower:

        reading = (
            db.query(ReadingActivity)
            .filter(
                ReadingActivity.user_id == user_id,
                ReadingActivity.status == "reading"
            )
            .all()
        )

        if not reading:
            return {
                "reply": "You're not currently reading any books."
            }

        book_titles = []

        for activity in reading:

            book = (
                db.query(Book)
                .filter(Book.id == activity.book_id)
                .first()
            )

            if book:
                book_titles.append(book.title)

        if book_titles:
            return {
                "reply": (
                    "You're currently reading: "
                    + ", ".join(book_titles)
                    + "."
                )
            }

        return {
            "reply": "You're not currently reading any books."
        }

    books = db.query(Book).all()

    if not books:
        return {
            "reply": "There are no books available in BookNest yet."
        }

        # Give a summary when the user asks about available books
    if (
        "what books are available" in message_lower
        or "what books do you have" in message_lower
        or "show me all books" in message_lower
    ):
        return {
            "reply": (
                f"BookNest currently has {len(books)} books. "
                "What would you like to explore — a category, "
                "an author, or a specific title?"
            )
        }

        # Check who wrote a specific book
    if "who wrote" in message_lower or "author of" in message_lower:

        for book in books:

            if book.title.lower() in message_lower:

                return {
                    "reply": (
                        f"\"{book.title}\" was written by "
                        f"{book.author}."
                    )
                }



    # Check for a specific book
    for book in books:
        if book.title.lower() in message_lower:
            return {
                "reply": f"Yes! BookNest has \"{book.title}\" by {book.author}."
            }

    # Check for books in a category
    categories = set(
        book.category.lower()
        for book in books
    )

    for category in categories:
        if category in message_lower:

            category_books = [
                book.title
                for book in books
                if book.category.lower() == category
            ]

            total_books = len(category_books)

            book_titles = category_books[:5]

            return {
                "reply": (
                    f"BookNest has {total_books}  {category}books. "
                    f"Here are {len(book_titles)} to start with:"
                    + ", ".join(book_titles)
                    + "."
                )
            }

    # Check for books by an author
    for book in books:

        author_lower = book.author.lower()

        if author_lower in message_lower:

            author_books = [
                item.title
                for item in books
                if item.author.lower() == author_lower
            ]

            return {
                "reply": (
                    f"Here are the books by {book.author}: "
                    + ", ".join(author_books)
                    + "."
                )
            }

    return {
        "reply": "I couldn't find that book, category, or author in BookNest."
    }