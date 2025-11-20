from pydantic import BaseModel

class UserCredentials(BaseModel):
    username: str
    password: str

class MovieCreate(BaseModel):
    title: str
    year: int

class MovieUpdate(BaseModel):
    title: str
    year: int

class ReviewCreate(BaseModel):
    movie_id: int
    username: str
    rating: int
    comment: str = ""

class ReviewUpdate(BaseModel):
    rating: int
    comment: str

class Movie(BaseModel):
    id: int
    title: str
    year: int

class Review(BaseModel):
    id: int
    username: str
    rating: int
    comment: str