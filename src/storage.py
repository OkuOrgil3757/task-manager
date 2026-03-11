"""JSON storage utilities for the task manager."""

import json
import os
from typing import Optional

from .task import Task

DEFAULT_FILE = "tasks.json"


def _get_path(file_path: Optional[str] = None) -> str:
    """Get the storage file path."""
    return file_path or DEFAULT_FILE


def load_tasks(file_path: Optional[str] = None) -> list[Task]:
    """Load all tasks from the JSON file."""
    path = _get_path(file_path)
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        data = json.load(f)
    return [Task.from_dict(t) for t in data.get("tasks", [])]


def save_tasks(tasks: list[Task], file_path: Optional[str] = None) -> None:
    """Save all tasks to the JSON file."""
    path = _get_path(file_path)
    data = {"tasks": [t.to_dict() for t in tasks]}
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def get_next_id(tasks: list[Task]) -> int:
    """Get the next available task ID."""
    if not tasks:
        return 1
    return max(t.id for t in tasks) + 1


def find_task_by_id(tasks: list[Task], task_id: int) -> Optional[Task]:
    """Find a task by its ID."""
    for task in tasks:
        if task.id == task_id:
            return task
    return None
