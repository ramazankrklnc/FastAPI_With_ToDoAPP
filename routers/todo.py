from http.client import responses
from starlette import status
from starlette.responses import RedirectResponse
from fastapi import APIRouter, Depends, Path, HTTPException, Request, Response
from sqlalchemy.orm import Session
from ..models import Base, ToDo
from ..database import engine, SessionLocal
from typing import Annotated
from pydantic import BaseModel, Field
from ..routers.auth import router as auth_router, templates
from ..routers.auth import get_current_user
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
import google.generativeai as genai
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage
import markdown
from bs4 import BeautifulSoup

router = APIRouter(
    prefix="/todo",
    tags=["Todo"],
)

templates = Jinja2Templates("app/templates")

class ToDoRequest(BaseModel):
    title: str = Field(min_length = 3)
    description: str = Field(min_length = 3, max_length = 1000)
    priority: int = Field(gt = 0, lt = 6)
    complete: bool

def get_db():
    db = SessionLocal()
    try:
        yield db  # yield, return gibi değer döndürmeye yarıyor ancak returndan farkı birden fazla değer döndürebilir.
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

def redirect_to_login():
    redirect_response = RedirectResponse(url="/auth/login_page", status_code = status.HTTP_302_FOUND)
    redirect_response.delete_cookie("access_token")
    return redirect_response

@router.get("/todo-page")
async def render_todo_page(request: Request, db: db_dependency):
    try:
        user = await get_current_user(request.cookies.get("access_token"))
        if user is None:
            return redirect_to_login()
        todos = db.query(ToDo).filter(ToDo.owner_id == user.get("id")).all()
        return templates.TemplateResponse("todo.html", {"request": request, "todos": todos, "user": user})
    except:
        return redirect_to_login()

@router.get("/add-todo-page")
async def render_add_todo_page(request: Request):
    try:
        user = await get_current_user(request.cookies.get("access_token"))
        if user is None:
            return redirect_to_login()
        return templates.TemplateResponse("add-todo.html", {"request": request, "user": user})
    except:
        return redirect_to_login()

@router.get("/edit-todo-page/{todo_id}")
async def render_edit_todo_page(request: Request, todo_id: int, db: db_dependency):
    try:
        user = await get_current_user(request.cookies.get("access_token"))
        if user is None:
            return redirect_to_login()
        todo = db.query(ToDo).filter(ToDo.id == todo_id).first()
        return templates.TemplateResponse("edit-todo.html", {"request": request, "todo": todo, "user": user})
    except:
        return redirect_to_login()

@router.get("/")
async def read_all(user: user_dependency,db: db_dependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return db.query(ToDo).filter(ToDo.owner == user.get('id')).all()

@router.get("/todo/{todo_id}", status_code = 200)
async def read_by_id(user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    todo = db.query(ToDo).filter(ToDo.id == todo_id).filter(ToDo.owner == user.get('id')).first()
    if todo is None:
        raise HTTPException(status_code = 404, detail = "ToDo not found")
    return todo

@router.post("/todo", status_code = 201)
async def create_todo(user: user_dependency, db: db_dependency, todo_request: ToDoRequest):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    todo = ToDo(**todo_request.dict(), owner_id= user.get('id'))
    todo.description = create_todo_with_gemini(todo_request.description)
    db.add(todo)
    db.commit()

@router.put("/todo/{todo_id}", status_code = 204)
async def update_todo(user: user_dependency, db: db_dependency, todo_request: ToDoRequest, todo_id: int = Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    todo = db.query(ToDo).filter(ToDo.id == todo_id).filter(ToDo.owner_id == user.get('id')).first()
    if todo is None:
        raise HTTPException(status_code =status.HTTP_404_NOT_FOUND, detail = "Todo not found")

    todo.title = todo_request.title
    todo.description = todo_request.description
    todo.priority = todo_request.priority
    todo.complete = todo_request.complete

    db.add(todo)
    db.commit()

@router.delete("/todo/{todo_id}", status_code = 204)
async def delete_by_id(user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    todo = db.query(ToDo).filter(ToDo.id == todo_id).filter(ToDo.owner == user.get('id')).first()
    if todo is None:
        raise HTTPException(status_code = 404, detail = "Todo not found")
    db.query(ToDo).filter(ToDo.id == todo_id).delete()
    db.delete(todo)
    db.commit()

# Gemininin yazdığı markdown formatını metne çevirme
def markdown_to_text(markdown_string):
    html = markdown.markdown(markdown_string)
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text()
    return text

def create_todo_with_gemini(todo_string: str):
    load_dotenv()
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
    llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview")
    response = llm.invoke(
        [
            HumanMessage(content = "I will provide you a todo item to add my to do list. What i want you to do is to create a longer and more Turkish comprehensive description of that todo item, my next message will be my todo:"),
            HumanMessage(content = todo_string)
        ]
    )
    return markdown_to_text(response.content)

"""
# Geminiyi test etme:
if __name__ == "__main__":
    print(create_todo_with_gemini("Buy Home"))
"""

