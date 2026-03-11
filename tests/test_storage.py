"""Tests for JSON storage utilities."""

import os
import tempfile

from src.task import Task
from src.storage import load_tasks, save_tasks, get_next_id, find_task_by_id


def test_load_tasks_empty_file():
    """Test loading tasks when file doesn't exist."""
    tasks = load_tasks("/tmp/nonexistent_tasks.json")
    assert tasks == []


def test_save_and_load_tasks():
    """Test saving and loading tasks roundtrip."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        path = f.name
    try:
        tasks = [
            Task(id=1, title="Task 1"),
            Task(id=2, title="Task 2", priority="high"),
        ]
        save_tasks(tasks, path)
        loaded = load_tasks(path)
        assert len(loaded) == 2
        assert loaded[0].title == "Task 1"
        assert loaded[1].priority == "high"
    finally:
        os.unlink(path)


def test_persistence_roundtrip():
    """Test that data persists correctly across save/load cycles."""
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        path = f.name
    try:
        tasks = [Task(id=1, title="Persist me", description="important")]
        save_tasks(tasks, path)
        loaded = load_tasks(path)
        assert loaded[0].title == "Persist me"
        assert loaded[0].description == "important"
        assert loaded[0].to_dict() == tasks[0].to_dict()
    finally:
        os.unlink(path)


def test_get_next_id_empty():
    """Test next ID with no tasks."""
    assert get_next_id([]) == 1


def test_get_next_id_with_tasks():
    """Test next ID with existing tasks."""
    tasks = [Task(id=1, title="A"), Task(id=5, title="B")]
    assert get_next_id(tasks) == 6


def test_find_task_by_id_found():
    """Test finding an existing task."""
    tasks = [Task(id=1, title="A"), Task(id=2, title="B")]
    task = find_task_by_id(tasks, 2)
    assert task is not None
    assert task.title == "B"


def test_find_task_by_id_not_found():
    """Test finding a non-existent task."""
    tasks = [Task(id=1, title="A")]
    assert find_task_by_id(tasks, 99) is None
