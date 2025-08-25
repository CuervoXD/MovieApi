from pydantic import BaseModel
from typing import Optional, List

class User(BaseModel):
    id: Optional[int] = None
    username: str

    class Config:
        from_attributes = True

class Movie(BaseModel):
    id: Optional[int] = None
    title: str
    genre: str
    rating: float

    class Config:
        from_attributes = True

class UserLike(BaseModel):
    id: Optional[int] = None
    user_id: int
    movie_id: int
    liked: bool

    class Config:
        from_attributes = True

class UserLikeCreate(BaseModel):
    user_id: int
    movie_id: int
    liked: bool

class UserLikeUpdate(BaseModel):
    liked: bool