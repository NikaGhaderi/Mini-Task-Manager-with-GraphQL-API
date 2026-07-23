from typing import List, Optional

import strawberry
from sqlalchemy.orm import Session

from app import models
from app.schema.types import Tag, Task, TaskStatus, tag_from_orm, task_from_orm


@strawberry.type
class Query:
    @strawberry.field
    def tasks(self, info: strawberry.Info, status: Optional[TaskStatus] = None) -> List[Task]:
        db: Session = info.context["db"]
        query = db.query(models.Task)
        if status is not None:
            query = query.filter(models.Task.status == models.TaskStatusEnum(status.value))
        return [task_from_orm(t) for t in query.all()]

    @strawberry.field
    def task(self, info: strawberry.Info, id: strawberry.ID) -> Optional[Task]:
        db: Session = info.context["db"]
        try:
            task_id = int(id)
        except ValueError:
            return None
        orm_task = db.query(models.Task).filter(models.Task.id == task_id).first()
        return task_from_orm(orm_task) if orm_task is not None else None

    @strawberry.field
    def tags(self, info: strawberry.Info) -> List[Tag]:
        db: Session = info.context["db"]
        return [tag_from_orm(t) for t in db.query(models.Tag).all()]
