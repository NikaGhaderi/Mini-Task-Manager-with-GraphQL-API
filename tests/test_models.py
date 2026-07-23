from app import models


def test_task_tag_many_to_many_relationship(db_session):
    tag1 = models.Tag(name="urgent")
    tag2 = models.Tag(name="work")
    task = models.Task(
        title="Write report",
        status=models.TaskStatusEnum.TODO,
        tags=[tag1, tag2],
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    assert task.id is not None
    assert {t.name for t in task.tags} == {"urgent", "work"}
    assert task in tag1.tasks
    assert task in tag2.tasks


def test_task_default_status_is_todo(db_session):
    task = models.Task(title="Untouched task")
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    assert task.status == models.TaskStatusEnum.TODO
