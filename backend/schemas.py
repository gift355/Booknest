from pydantic import BaseModel, EmailStr, Field

#User schema
class UserCreate(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=128)

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    username: str

    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

#Book schemas
class BookCreate(BaseModel):
    title: str = Field(
        min_length=1,
        max_length=255
    )

    author: str = Field(
        min_length=1,
        max_length=255
    )

    description: str = Field(
        min_length=1
    )

    category: str = Field(
        min_length=1,
        max_length=100
    )

    cover_image: str | None = None
    book_file: str | None = None
    published_year: int | None = None

class BookUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=255
    )

    author: str | None = Field(
        default=None,
        min_length=1,
        max_length=255
    )

    description: str | None = Field(
        default=None,
        min_length=1
    )

    category: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    cover_image: str | None = None
    book_file: str | None = None
    published_year: int | None = None


class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    description: str
    category: str
    cover_image: str | None
    book_file: str | None
    published_year: int | None