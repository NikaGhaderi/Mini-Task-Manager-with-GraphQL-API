from datetime import date

import strawberry

from app import models
from app.schema.queries import Query

schema = strawberry.Schema(query=Query)


def _seed_tasks(db_session):
    tag = models.Tag(name="work")
    t1 = models.Task(title="Write report", status=models.TaskStatusEnum.TODO, tags=[tag])
    t2 = models.Task(
        title="Review PR",
        status=models.TaskStatusEnum.DOING,
        due_date=date(2026, 8, 1),
    )
    db_session.add_all([t1, t2])
    db_session.commit()
    db_session.refresh(t1)
    db_session.refresh(t2)
    return t1, t2


def test_tasks_returns_all_tasks_when_no_status_filter(db_session):
    _seed_tasks(db_session)

    result = schema.execute_sync("{ tasks { title status } }", context_value={"db": db_session})

    assert result.errors is None
    titles = {t["title"] for t in result.data["tasks"]}
    assert titles == {"Write report", "Review PR"}


def test_tasks_filters_by_status(db_session):
    _seed_tasks(db_session)

    result = schema.execute_sync(
        "query($status: TaskStatus) { tasks(status: $status) { title } }",
        variable_values={"status": "DOING"},
        context_value={"db": db_session},
    )

    assert result.errors is None
    titles = [t["title"] for t in result.data["tasks"]]
    assert titles == ["Review PR"]


def test_task_returns_single_task_with_tags(db_session):
    t1, _ = _seed_tasks(db_session)

    result = schema.execute_sync(
        "query($id: ID!) { task(id: $id) { title tags { name } } }",
        variable_values={"id": str(t1.id)},
        context_value={"db": db_session},
    )

    assert result.errors is None
    assert result.data["task"]["title"] == "Write report"
    assert result.data["task"]["tags"] == [{"name": "work"}]


def test_task_returns_none_for_missing_id(db_session):
    result = schema.execute_sync(
        "query($id: ID!) { task(id: $id) { title } }",
        variable_values={"id": "99999"},
        context_value={"db": db_session},
    )

    assert result.errors is None
    assert result.data["task"] is None


def test_tags_returns_all_tags(db_session):
    _seed_tasks(db_session)

    result = schema.execute_sync("{ tags { name } }", context_value={"db": db_session})

    assert result.errors is None
    assert result.data["tags"] == [{"name": "work"}]
