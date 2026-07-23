from datetime import date

from app import models
from app.schema.types import TaskStatus, task_from_orm


def test_task_from_orm_converts_fields_and_tags(db_session):
    tag = models.Tag(name="personal")
    orm_task = models.Task(
        title="Buy groceries",
        description="Milk, eggs",
        due_date=date(2026, 7, 25),
        status=models.TaskStatusEnum.TODO,
        tags=[tag],
    )
    db_session.add(orm_task)
    db_session.commit()
    db_session.refresh(orm_task)

    result = task_from_orm(orm_task)

    assert str(result.id) == str(orm_task.id)
    assert result.title == "Buy groceries"
    assert result.description == "Milk, eggs"
    assert result.due_date == date(2026, 7, 25)
    assert result.status == TaskStatus.TODO
    assert len(result.tags) == 1
    assert result.tags[0].name == "personal"


def test_task_from_orm_handles_no_tags(db_session):
    orm_task = models.Task(title="No tags here")
    db_session.add(orm_task)
    db_session.commit()
    db_session.refresh(orm_task)

    result = task_from_orm(orm_task)

    assert result.tags == []
    assert result.description is None
    assert result.due_date is None
