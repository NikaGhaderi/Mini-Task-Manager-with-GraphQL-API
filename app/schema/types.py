from datetime import date
from enum import Enum
from typing import List, Optional

import strawberry

from app import models


@strawberry.enum
class TaskStatus(Enum):
    TODO = "TODO"
    DOING = "DOING"
    DONE = "DONE"


@strawberry.type
class Tag:
    id: strawberry.ID
    name: str


@strawberry.type
class Task:
    id: strawberry.ID
    title: str
    description: Optional[str]
    due_date: Optional[date]
    status: TaskStatus
    tags: List[Tag]


@strawberry.input
class CreateTaskInput:
    title: str
    description: Optional[str] = None
    due_date: Optional[date] = None
    tags: Optional[List[str]] = None


@strawberry.input
class UpdateTaskInput:
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[date] = None
    tags: Optional[List[str]] = None


def tag_from_orm(orm_tag: "models.Tag") -> Tag:
    return Tag(id=strawberry.ID(str(orm_tag.id)), name=orm_tag.name)


def task_from_orm(orm_task: "models.Task") -> Task:
    return Task(
        id=strawberry.ID(str(orm_task.id)),
        title=orm_task.title,
        description=orm_task.description,
        due_date=orm_task.due_date,
        status=TaskStatus(orm_task.status.value),
        tags=[tag_from_orm(t) for t in orm_task.tags],
    )
