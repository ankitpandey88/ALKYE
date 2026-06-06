from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from database import get_db
from app.models.user import User
from app.models.task import Task, TaskPriorityEnum
from app.api.dependencies import get_current_user, get_current_admin_user
from app.services.cache import get_user_tasks, set_user_tasks, invalidate_user_tasks

router = APIRouter(prefix="/tasks", tags=["tasks"])


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: TaskPriorityEnum = TaskPriorityEnum.medium


class TaskAssign(BaseModel):
    task_ids: List[int]
    assign_to_email: EmailStr


@router.post("")
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    db_task = Task(
        title=task.title,
        description=task.description,
        priority=task.priority,
        created_by_id=admin.id,
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return {
        "id": db_task.id,
        "title": db_task.title,
        "status": db_task.status,
        "priority": db_task.priority,
    }


@router.post("/assign")
def assign_tasks(
    assignment: TaskAssign,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin_user),
):
    user = db.query(User).filter(User.email == assignment.assign_to_email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User to assign not found")

    tasks = db.query(Task).filter(Task.id.in_(assignment.task_ids)).all()
    for t in tasks:
        t.assigned_to_id = user.id
    db.commit()

    # Invalidate cache for the assigned user
    invalidate_user_tasks(user.id)

    return {"message": f"Assigned {len(tasks)} tasks to {user.email}"}


@router.get("/view-my-tasks")
def view_my_tasks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    # Check cache
    cached_data, hit = get_user_tasks(current_user.id)
    if hit:
        return {
            "user": {"email": current_user.email, "role": current_user.role.value},
            "tasks": cached_data,
            "summary": {"total_assigned_tasks": len(cached_data)},
            "cache": {"hit": True},
        }

    # Cache miss, fetch from DB
    tasks = db.query(Task).filter(Task.assigned_to_id == current_user.id).all()
    tasks_data = [
        {
            "id": t.id,
            "title": t.title,
            "status": t.status.value,
            "priority": t.priority.value,
            "assigned_to": current_user.email,
        }
        for t in tasks
    ]

    set_user_tasks(current_user.id, tasks_data)

    return {
        "user": {"email": current_user.email, "role": current_user.role.value},
        "tasks": tasks_data,
        "summary": {"total_assigned_tasks": len(tasks_data)},
        "cache": {"hit": False},
    }
