"""Tests for the Task dataclass."""

from src.task import Task


def test_task_creation():
    """Test creating a task with required fields."""
    task = Task(id=1, title="Test task")
    assert task.id == 1
    assert task.title == "Test task"
    assert task.description == ""
    assert task.priority == "medium"
    assert task.status == "todo"


def test_task_creation_with_all_fields():
    """Test creating a task with all fields."""
    task = Task(
        id=1,
        title="Test task",
        description="A description",
        due_date="2026-04-01",
        priority="high",
        status="todo",
    )
    assert task.description == "A description"
    assert task.due_date == "2026-04-01"
    assert task.priority == "high"


def test_task_to_dict():
    """Test converting a task to dictionary."""
    task = Task(id=1, title="Test task")
    d = task.to_dict()
    assert d["id"] == 1
    assert d["title"] == "Test task"
    assert "created_at" in d
    assert "updated_at" in d


def test_task_from_dict():
    """Test creating a task from dictionary."""
    data = {
        "id": 1,
        "title": "Test task",
        "description": "",
        "due_date": None,
        "priority": "medium",
        "status": "todo",
        "created_at": "2026-03-11T10:00:00",
        "updated_at": "2026-03-11T10:00:00",
    }
    task = Task.from_dict(data)
    assert task.id == 1
    assert task.title == "Test task"


def test_task_roundtrip():
    """Test dict -> Task -> dict roundtrip."""
    task = Task(id=1, title="Roundtrip test")
    d = task.to_dict()
    task2 = Task.from_dict(d)
    assert task2.to_dict() == d


def test_mark_done():
    """Test marking a task as done."""
    task = Task(id=1, title="Test task")
    task.mark_done()
    assert task.status == "done"


def test_mark_todo():
    """Test marking a task back to todo."""
    task = Task(id=1, title="Test task", status="done")
    task.mark_todo()
    assert task.status == "todo"
