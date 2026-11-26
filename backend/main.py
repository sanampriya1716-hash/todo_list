
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from database import get_connection

app = FastAPI(title="To-Do List API")


# Task data model
class Task(BaseModel):
    title: str
    description: Optional[str] = ""
    due_date: Optional[str] = ""
    priority: str = "Medium"


# Update task model
class TaskUpdate(BaseModel):
    title: str
    description: Optional[str] = ""
    due_date: Optional[str] = ""
    priority: str = "Medium"
    completed: bool = False


# Home API
@app.get("/")
def home():
    return {"message": "Welcome to To-Do List API"}


# Add new task
@app.post("/tasks/")
def add_task(task: Task):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO tasks
        (title, description, due_date, priority)
        VALUES (?, ?, ?, ?)
    """, (
        task.title,
        task.description,
        task.due_date,
        task.priority
    ))

    conn.commit()
    task_id = cursor.lastrowid
    conn.close()

    return {
        "message": "Task added successfully",
        "task_id": task_id
    }


# Get all tasks
@app.get("/tasks/")
def get_tasks():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tasks")
    tasks = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return tasks


# Get task by ID
@app.get("/tasks/{task_id}")
def get_task(task_id: int):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM tasks WHERE id = ?",
        (task_id,)
    )

    task = cursor.fetchone()
    conn.close()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return dict(task)


# Update task
@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: TaskUpdate):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE tasks
        SET title = ?, description = ?,
            due_date = ?, priority = ?,
            completed = ?
        WHERE id = ?
    """, (
        task.title,
        task.description,
        task.due_date,
        task.priority,
        int(task.completed),
        task_id
    ))

    conn.commit()
    updated = cursor.rowcount
    conn.close()

    if updated == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {"message": "Task updated successfully"}


# Delete task
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )

    conn.commit()
    deleted = cursor.rowcount
    conn.close()

    if deleted == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {"message": "Task deleted successfully"}
