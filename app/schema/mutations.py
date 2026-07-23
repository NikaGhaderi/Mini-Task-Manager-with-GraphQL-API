from typing import List, Optional

import strawberry
from sqlalchemy.orm import Session

from app import models
from app.schema.types import CreateTaskInput, Task, TaskStatus, UpdateTaskInput, task_from_orm


def _get_or_create_tags(db: Session, tag_names: List[str]) -> List[models.Tag]:
    tags = []
    for name in tag_names:
        tag = db.query(models.Tag).filter(models.Tag.name == name).first()
        if tag is None:
            tag = models.Tag(name=name)
            db.add(tag)
            db.flush()
        tags.append(tag)
    return tags


@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_task(self, info: strawberry.Info, input: CreateTaskInput) -> Task:
        db: Session = info.context["db"]
        orm_task = models.Task(
            title=input.title,
            description=input.description,
            due_date=input.due_date,
            status=models.TaskStatusEnum.TODO,
        )
        if input.tags:
            orm_task.tags = _get_or_create_tags(db, input.tags)
        db.add(orm_task)
        db.commit()
        db.refresh(orm_task)
        return task_from_orm(orm_task)

    @strawberry.mutation
    def update_task(
        self, info: strawberry.Info, id: strawberry.ID, input: UpdateTaskInput
    ) -> Optional[Task]:
        db: Session = info.context["db"]
        try:
            task_id = int(id)
        except ValueError:
            return None
        orm_task = db.query(models.Task).filter(models.Task.id == task_id).first()
        if orm_task is None:
            return None
        if input.title is not None:
            orm_task.title = input.title
        if input.description is not None:
            orm_task.description = input.description
        if input.due_date is not None:
            orm_task.due_date = input.due_date
        if input.tags is not None:
            orm_task.tags = _get_or_create_tags(db, input.tags)
        db.commit()
        db.refresh(orm_task)
        return task_from_orm(orm_task)

    @strawberry.mutation
    def delete_task(self, info: strawberry.Info, id: strawberry.ID) -> bool:
        db: Session = info.context["db"]
        try:
            task_id = int(id)
        except ValueError:
            return False
        orm_task = db.query(models.Task).filter(models.Task.id == task_id).first()
        if orm_task is None:
            return False
        db.delete(orm_task)
        db.commit()
        return True

    @strawberry.mutation
    def update_task_status(
        self, info: strawberry.Info, id: strawberry.ID, status: TaskStatus
    ) -> Optional[Task]:
        db: Session = info.context["db"]
        try:
            task_id = int(id)
        except ValueError:
            return None
        orm_task = db.query(models.Task).filter(models.Task.id == task_id).first()
        if orm_task is None:
            return None
        orm_task.status = models.TaskStatusEnum(status.value)
        db.commit()
        db.refresh(orm_task)
        return task_from_orm(orm_task)
