from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select
from uuid import UUID

from app.core.db import get_session
from app.models.task import Task
from app.core.config import settings

templates = Jinja2Templates(directory="app/templates")
router = APIRouter(include_in_schema=False)

@router.get("/", response_class=HTMLResponse)
def index(request: Request, session: Session = Depends(get_session)):
    tasks = session.exec(select(Task).order_by(Task.created_at.desc())).all()
    return templates.TemplateResponse("tasks.html", {"request": request, "tasks": tasks})

@router.get("/tasks/{task_id}", response_class=HTMLResponse)
def task_detail(request: Request, task_id: UUID, session: Session = Depends(get_session)):
    task = session.get(Task, task_id)
    return templates.TemplateResponse("task_detail.html", {"request": request, "task": task})

@router.post("/tasks/new")
def create_task_form(
    title: str = Form(...),
    description: str = Form(None),
    session: Session = Depends(get_session)
):
    task = Task(title=title, description=description)
    session.add(task)
    session.commit()
    return RedirectResponse(url="/", status_code=303)
