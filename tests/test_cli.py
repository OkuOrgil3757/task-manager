"""Tests for CLI commands."""

import os
import tempfile

from click.testing import CliRunner

from src.cli import cli
from src.storage import load_tasks, save_tasks
from src.task import Task


def _run(args, tasks_file):
    """Helper to run CLI commands with a custom tasks file."""
    runner = CliRunner()
    env = {}
    # Monkey-patch the default file for tests
    import src.storage as storage
    original = storage.DEFAULT_FILE
    storage.DEFAULT_FILE = tasks_file
    try:
        result = runner.invoke(cli, args)
    finally:
        storage.DEFAULT_FILE = original
    return result


class TestAdd:
    def test_add_basic(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        result = _run(["add", "Buy milk"], f)
        assert result.exit_code == 0
        assert "Added task 1" in result.output
        tasks = load_tasks(f)
        assert len(tasks) == 1
        assert tasks[0].title == "Buy milk"

    def test_add_with_options(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        result = _run(
            ["add", "Study", "--description", "Math homework", "--priority", "high", "--due", "2026-04-01"],
            f,
        )
        assert result.exit_code == 0
        tasks = load_tasks(f)
        assert tasks[0].description == "Math homework"
        assert tasks[0].priority == "high"
        assert tasks[0].due_date == "2026-04-01"

    def test_add_increments_id(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        _run(["add", "First"], f)
        _run(["add", "Second"], f)
        tasks = load_tasks(f)
        assert tasks[0].id == 1
        assert tasks[1].id == 2


class TestList:
    def _seed(self, f):
        tasks = [
            Task(id=1, title="Task A", priority="high", status="todo"),
            Task(id=2, title="Task B", priority="low", status="done"),
            Task(id=3, title="Task C", priority="high", status="done"),
        ]
        save_tasks(tasks, f)

    def test_list_all(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        self._seed(f)
        result = _run(["list"], f)
        assert result.exit_code == 0
        assert "Task A" in result.output
        assert "Task B" in result.output
        assert "Task C" in result.output

    def test_list_filter_status(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        self._seed(f)
        result = _run(["list", "--status", "done"], f)
        assert "Task A" not in result.output
        assert "Task B" in result.output
        assert "Task C" in result.output

    def test_list_filter_priority(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        self._seed(f)
        result = _run(["list", "--priority", "high"], f)
        assert "Task A" in result.output
        assert "Task B" not in result.output

    def test_list_empty(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        result = _run(["list"], f)
        assert "No tasks found" in result.output


class TestDone:
    def test_mark_done(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        save_tasks([Task(id=1, title="Do it")], f)
        result = _run(["done", "1"], f)
        assert result.exit_code == 0
        assert "marked as done" in result.output
        tasks = load_tasks(f)
        assert tasks[0].status == "done"

    def test_done_not_found(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        save_tasks([], f)
        result = _run(["done", "99"], f)
        assert result.exit_code != 0
        assert "not found" in result.output


class TestDelete:
    def test_delete_task(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        save_tasks([Task(id=1, title="Remove me"), Task(id=2, title="Keep me")], f)
        result = _run(["delete", "1"], f)
        assert result.exit_code == 0
        assert "deleted" in result.output
        tasks = load_tasks(f)
        assert len(tasks) == 1
        assert tasks[0].id == 2

    def test_delete_not_found(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        save_tasks([], f)
        result = _run(["delete", "99"], f)
        assert result.exit_code != 0


class TestEdit:
    def test_edit_title(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        save_tasks([Task(id=1, title="Old title")], f)
        result = _run(["edit", "1", "--title", "New title"], f)
        assert result.exit_code == 0
        assert "updated" in result.output
        tasks = load_tasks(f)
        assert tasks[0].title == "New title"

    def test_edit_multiple_fields(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        save_tasks([Task(id=1, title="Task")], f)
        _run(["edit", "1", "--title", "Updated", "--priority", "high", "--due", "2026-05-01"], f)
        tasks = load_tasks(f)
        assert tasks[0].title == "Updated"
        assert tasks[0].priority == "high"
        assert tasks[0].due_date == "2026-05-01"

    def test_edit_not_found(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        save_tasks([], f)
        result = _run(["edit", "99", "--title", "Nope"], f)
        assert result.exit_code != 0


class TestSearch:
    def test_search_by_title(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        save_tasks(
            [Task(id=1, title="Buy groceries"), Task(id=2, title="Read book")], f
        )
        result = _run(["search", "groceries"], f)
        assert "Buy groceries" in result.output
        assert "Read book" not in result.output

    def test_search_by_description(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        save_tasks(
            [Task(id=1, title="Shopping", description="milk and eggs")], f
        )
        result = _run(["search", "milk"], f)
        assert "Shopping" in result.output

    def test_search_no_results(self, tmp_path):
        f = str(tmp_path / "tasks.json")
        save_tasks([Task(id=1, title="Something")], f)
        result = _run(["search", "nonexistent"], f)
        assert "No matching tasks" in result.output
