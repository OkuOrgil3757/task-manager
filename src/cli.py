"""CLI interface for the task manager using Click."""

import click

from .task import Task
from .storage import load_tasks, save_tasks, get_next_id, find_task_by_id


@click.group()
def cli():
    """A CLI task manager for personal productivity."""
    pass


@cli.command()
@click.argument("title")
@click.option("--description", "-d", default="", help="Task description")
@click.option("--due", default=None, help="Due date (YYYY-MM-DD)")
@click.option(
    "--priority",
    "-p",
    type=click.Choice(["high", "medium", "low"], case_sensitive=False),
    default="medium",
    help="Task priority",
)
def add(title: str, description: str, due: str | None, priority: str) -> None:
    """Add a new task."""
    tasks = load_tasks()
    new_id = get_next_id(tasks)
    task = Task(
        id=new_id,
        title=title,
        description=description,
        due_date=due,
        priority=priority,
    )
    tasks.append(task)
    save_tasks(tasks)
    click.echo(f"Added task {new_id}: {title}")


@cli.command("list")
@click.option(
    "--status",
    "-s",
    type=click.Choice(["todo", "done"], case_sensitive=False),
    default=None,
    help="Filter by status",
)
@click.option(
    "--priority",
    "-p",
    type=click.Choice(["high", "medium", "low"], case_sensitive=False),
    default=None,
    help="Filter by priority",
)
def list_tasks(status: str | None, priority: str | None) -> None:
    """List tasks with optional filters."""
    tasks = load_tasks()
    if status:
        tasks = [t for t in tasks if t.status == status]
    if priority:
        tasks = [t for t in tasks if t.priority == priority]

    if not tasks:
        click.echo("No tasks found.")
        return

    for t in tasks:
        done_marker = "x" if t.status == "done" else " "
        due_str = f" (due: {t.due_date})" if t.due_date else ""
        click.echo(f"[{done_marker}] {t.id}. {t.title} [{t.priority}]{due_str}")


@cli.command()
@click.argument("task_id", type=int)
def done(task_id: int) -> None:
    """Mark a task as done."""
    tasks = load_tasks()
    task = find_task_by_id(tasks, task_id)
    if not task:
        click.echo(f"Task {task_id} not found.", err=True)
        raise SystemExit(1)
    task.mark_done()
    save_tasks(tasks)
    click.echo(f"Task {task_id} marked as done.")


@cli.command()
@click.argument("task_id", type=int)
def delete(task_id: int) -> None:
    """Delete a task."""
    tasks = load_tasks()
    task = find_task_by_id(tasks, task_id)
    if not task:
        click.echo(f"Task {task_id} not found.", err=True)
        raise SystemExit(1)
    tasks = [t for t in tasks if t.id != task_id]
    save_tasks(tasks)
    click.echo(f"Task {task_id} deleted.")


@cli.command()
@click.argument("task_id", type=int)
@click.option("--title", "-t", default=None, help="New title")
@click.option("--description", "-d", default=None, help="New description")
@click.option("--due", default=None, help="New due date (YYYY-MM-DD)")
@click.option(
    "--priority",
    "-p",
    type=click.Choice(["high", "medium", "low"], case_sensitive=False),
    default=None,
    help="New priority",
)
def edit(
    task_id: int,
    title: str | None,
    description: str | None,
    due: str | None,
    priority: str | None,
) -> None:
    """Edit an existing task."""
    tasks = load_tasks()
    task = find_task_by_id(tasks, task_id)
    if not task:
        click.echo(f"Task {task_id} not found.", err=True)
        raise SystemExit(1)

    if title is not None:
        task.title = title
    if description is not None:
        task.description = description
    if due is not None:
        task.due_date = due
    if priority is not None:
        task.priority = priority

    from datetime import datetime

    task.updated_at = datetime.now().isoformat()
    save_tasks(tasks)
    click.echo(f"Task {task_id} updated.")


@cli.command()
@click.argument("keyword")
def search(keyword: str) -> None:
    """Search tasks by keyword."""
    tasks = load_tasks()
    keyword_lower = keyword.lower()
    matches = [
        t
        for t in tasks
        if keyword_lower in t.title.lower() or keyword_lower in t.description.lower()
    ]
    if not matches:
        click.echo("No matching tasks found.")
        return

    for t in matches:
        done_marker = "x" if t.status == "done" else " "
        click.echo(f"[{done_marker}] {t.id}. {t.title} [{t.priority}]")


if __name__ == "__main__":
    cli()
