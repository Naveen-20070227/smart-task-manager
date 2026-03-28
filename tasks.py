from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timezone

from database import get_db
import models
import schemas
from security import get_current_user

router = APIRouter()


def compute_status(task: models.Task) -> schemas.TaskStatus:
    """Compute dynamic task status based on completion and deadline."""
    if task.is_completed:
        return schemas.TaskStatus.completed
    if task.deadline:
        now = datetime.now(timezone.utc)
        deadline = task.deadline
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=timezone.utc)
        if now > deadline:
            return schemas.TaskStatus.overdue
    return schemas.TaskStatus.pending


def task_to_response(task: models.Task) -> schemas.TaskResponse:
    return schemas.TaskResponse(
        id=task.id,
        title=task.title,
        description=task.description,
        priority=task.priority,
        deadline=task.deadline,
        is_completed=task.is_completed,
        status=compute_status(task),
        created_at=task.created_at,
        updated_at=task.updated_at,
        owner_id=task.owner_id,
    )


@router.get("/", response_model=List[schemas.TaskResponse])
def get_tasks(
    status_filter: Optional[str] = Query(None, alias="status"),
    priority: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    query = db.query(models.Task).filter(models.Task.owner_id == current_user.id)

    if priority:
        query = query.filter(models.Task.priority == priority)

    tasks = query.order_by(models.Task.created_at.desc()).all()
    responses = [task_to_response(t) for t in tasks]

    if status_filter and status_filter != "all":
        responses = [r for r in responses if r.status == status_filter]

    return responses


@router.post("/", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    task_data: schemas.TaskCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = models.Task(
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        deadline=task_data.deadline,
        owner_id=current_user.id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task_to_response(task)


@router.get("/stats", response_model=schemas.TaskStats)
def get_task_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    tasks = db.query(models.Task).filter(models.Task.owner_id == current_user.id).all()
    responses = [task_to_response(t) for t in tasks]
    return schemas.TaskStats(
        total=len(responses),
        pending=sum(1 for r in responses if r.status == schemas.TaskStatus.pending),
        completed=sum(1 for r in responses if r.status == schemas.TaskStatus.completed),
        overdue=sum(1 for r in responses if r.status == schemas.TaskStatus.overdue),
    )


@router.get("/{task_id}", response_model=schemas.TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task_to_response(task)


@router.put("/{task_id}", response_model=schemas.TaskResponse)
def update_task(
    task_id: int,
    task_data: schemas.TaskUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_fields = task_data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(task, field, value)

    task.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(task)
    return task_to_response(task)


@router.patch("/{task_id}/toggle", response_model=schemas.TaskResponse)
def toggle_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.is_completed = not task.is_completed
    task.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(task)
    return task_to_response(task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()
