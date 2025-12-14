from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException
from . import models, schemas
from datetime import datetime

# Helper for case-insensitive unique title check
def check_title_unique(db: Session, title: str, exclude_id: int = None):
    query = db.query(models.Task).filter(func.lower(models.Task.title) == title.lower())
    if exclude_id:
        query = query.filter(models.Task.id != exclude_id)
    if query.first():
        raise HTTPException(status_code=409, detail="Task with this title already exists")

# Helper for recursive priority shifting
def shift_priority(db: Session, priority: int):
    """
    Recursively shift priorities if a conflict exists.
    If priority > 5, raise 409 Conflict.
    """
    if priority > 5:
        raise HTTPException(status_code=409, detail="Priority shift caused overflow beyond 5")
    
    existing_task = db.query(models.Task).filter(models.Task.priority == priority).first()
    if existing_task:
        # Cascade shift next one
        shift_priority(db, priority + 1)
        # Move current one
        existing_task.priority += 1
        # No commit here, part of larger transaction

def create_task(db: Session, task: schemas.TaskCreate):
    # 1. Check Unique Title
    check_title_unique(db, task.title)
    
    # 2. Priority Auto-Balancing
    shift_priority(db, task.priority)
    
    db_task = models.Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

def get_task(db: Session, task_id: int):
    return db.query(models.Task).filter(models.Task.id == task_id).first()

def get_tasks(db: Session, skip: int = 0, limit: int = 100, 
              status: models.TaskStatus = None, 
              min_priority: int = None, 
              created_before: datetime = None, 
              search: str = None):
    
    query = db.query(models.Task)
    
    if status:
        query = query.filter(models.Task.status == status)
    if min_priority:
        query = query.filter(models.Task.priority >= min_priority)
    if created_before:
        query = query.filter(models.Task.created_at < created_before)
    if search:
        search_fmt = f"%{search}%"
        query = query.filter(
            (models.Task.title.ilike(search_fmt)) | 
            (models.Task.description.ilike(search_fmt))
        )
        
    return query.offset(skip).limit(limit).all()

def update_task(db: Session, task_id: int, task_update: schemas.TaskUpdate):
    db_task = get_task(db, task_id)
    if not db_task:
        return None
    
    # 1. Check Unique Title if changing
    if task_update.title and task_update.title.lower() != db_task.title.lower():
        check_title_unique(db, task_update.title, exclude_id=task_id)
        
    # 2. Status Transition Logic
    if task_update.status:
        # Reject transition FROM completed to anything else
        if db_task.status == models.TaskStatus.completed and task_update.status != models.TaskStatus.completed:
             raise HTTPException(status_code=400, detail="Cannot change status from completed")
        
        # Handle TO completed
        if task_update.status == models.TaskStatus.completed and db_task.status != models.TaskStatus.completed:
            db_task.completed_at = datetime.utcnow()
        # Handle TO not completed (if we were allowed to switch back, but here we cover creates/updates where it wasn't completed yet)
        elif task_update.status != models.TaskStatus.completed:
            db_task.completed_at = None

    # 3. Priority Balancing if changing
    if task_update.priority is not None and task_update.priority != db_task.priority:
        shift_priority(db, task_update.priority)
        
    update_data = task_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_task, key, value)
        
    db.commit()
    db.refresh(db_task)
    return db_task

def delete_task(db: Session, task_id: int):
    db_task = get_task(db, task_id)
    if db_task:
        db.delete(db_task)
        db.commit()
    return db_task
