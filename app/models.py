import enum

from sqlalchemy import Column, Date, Enum as SAEnum, ForeignKey, Integer, String, Table
from sqlalchemy.orm import relationship

from app.database import Base


class TaskStatusEnum(str, enum.Enum):
    TODO = "TODO"
    DOING = "DOING"
    DONE = "DONE"


task_tags = Table(
    "task_tags",
    Base.metadata,
    Column("task_id", Integer, ForeignKey("tasks.id"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id"), primary_key=True),
)


class Tag(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False, index=True)

    tasks = relationship("Task", secondary=task_tags, back_populates="tags")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    due_date = Column(Date, nullable=True)
    status = Column(SAEnum(TaskStatusEnum), nullable=False, default=TaskStatusEnum.TODO)

    tags = relationship("Tag", secondary=task_tags, back_populates="tasks")
