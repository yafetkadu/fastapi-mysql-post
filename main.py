# Imports 
from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel
from typing import Annotated
import models
from database import engine, SessionLocal
from sqlalchemy.orm import Session

from dotenv import load_dotenv
import os


# Setups
app = FastAPI()
models.Base.metadata.create_all(bind=engine)

# validating requests
class PostBase(BaseModel):
    title: str
    content: str
    user_id: int

class UserBase(BaseModel):
    username: str


# Dependincy for our database (whenever you want to access the database we call this method)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close() 


db_dependency = Annotated[Session, Depends(get_db)]

# API end Points

# Post end points
@app.post("/posts/", status_code=status.HTTP_201_CREATED)
async def create_posts(post: PostBase, db: db_dependency):
    db_post = models.Post(**post.model_dump())
    db.add(db_post)
    db.commit()

@app.get("/posts/{post_id}", status_code=status.HTTP_200_OK)
async def get_posts(post_id: int, db: db_dependency):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if post is None:
        raise HTTPException(status_code=404, detail="Post Id Does Not or No longer exists")
    return post

@app.delete("/post/{post_id}", status_code=status.HTTP_200_OK)
async def delete_posts(post_id: int, db: db_dependency):
    #post = db.query(models.Post).delete(models.Post == post_id)
    db_post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if db_post is None:
        raise HTTPException(status_code=404, detail="post not found")
    #db.query(models.Post).delete(db_post)
    db.delete(db_post)
    db.commit()
    return {"post": db_post, "status": "Deleted Post"}
# User endPoints
@app.post("/users", status_code=status.HTTP_201_CREATED)
async def create_user(user: UserBase, db: db_dependency):
    db_user = models.User(**user.model_dump())
    db.add(db_user)
    db.commit()


@app.get("/users/{user_id}", status_code=status.HTTP_200_OK)
async def read_user(user_id: int, db: db_dependency):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User Not Found")
    return user

